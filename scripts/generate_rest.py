#!/usr/bin/env python3
"""Generate the REST/OpenAPI layer of discord.rt from the official Discord spec.

Reads discord/discord-api-spec specs/openapi.json and emits:
  - src/all/rest_generated.rt: one api_* method per OpenAPI operation
    (path params typed, optional query string, optional JSON body,
     decoded JsonValue or empty response).
  - src/all/model_generated.rt: from_json decoders for object schemas that
    are not already hand-written (and decodable) in src/all/model.rt.
  - src/all/typed_generated.rt: typed request body structs with setters and
    to_json serializers, typed query builders with URL encoding, and one
    api_*_typed helper per operation returning decoded typed responses.

Hand-written typed models/helpers remain the primary API; this generated
layer guarantees whole-spec coverage from the official OpenAPI only.
Usage: python scripts/generate_rest.py [path-to-openapi.json]
"""
import json
import os
import re
import sys

KEYWORDS = {
    "as", "async", "await", "break", "const", "continue", "crate", "dyn",
    "else", "enum", "extern", "false", "fn", "for", "if", "impl", "in",
    "let", "loop", "match", "mod", "move", "mut", "pub", "ref", "return",
    "self", "Self", "static", "struct", "super", "trait", "true", "type",
    "unsafe", "use", "where", "while", "abstract", "become", "box", "do",
    "final", "macro", "override", "priv", "typeof", "unsized", "virtual",
    "yield", "try",
}

def sanitize_field(name):
    s = re.sub(r"[^A-Za-z0-9_]", "_", name)
    if s and s[0].isdigit():
        s = "f_" + s
    if s in KEYWORDS:
        s = s + "_"
    return s

def sanitize_type(name):
    s = re.sub(r"[^A-Za-z0-9_]", "_", name)
    if s and s[0].isdigit():
        s = "Gen" + s
    if s in KEYWORDS:
        s = s + "_"
    return s

def snow_hint(prop):
    if prop == "custom_id" or prop.endswith("_custom_id"):
        return False
    return prop == "id" or prop.endswith("_id") or prop.endswith("_ids")

def is_null_branch(b):
    return isinstance(b, dict) and b.get("type") == "null"

def is_nullable(schema):
    if not isinstance(schema, dict):
        return False
    if schema.get("nullable") is True:
        return True
    t = schema.get("type")
    if isinstance(t, list) and "null" in t:
        return True
    for key in ("oneOf", "anyOf"):
        for b in schema.get(key, []) or []:
            if is_null_branch(b):
                return True
    return False

class Gen:
    def __init__(self, spec, model_rs_text):
        self.schemas = spec.get("components", {}).get("schemas", {})
        self.existing_structs = set(re.findall(r"pub struct (\w+)", model_rs_text))
        self.existing_decodable = self._decodable_structs(model_rs_text)
        self.name_map = {}
        used = set()
        for name, sch in self.schemas.items():
            if not self.is_object_schema(sch):
                continue
            if name in self.existing_decodable:
                self.name_map[name] = "crate::model::" + name
                continue
            gn = sanitize_type(name)
            base = gn
            n = 2
            while gn in used:
                gn = base + "_" + str(n)
                n += 1
            used.add(gn)
            self.name_map[name] = gn
        self.union_enums = []
        self.union_by_sig = {}
        self.used_union_names = set()

    def _decodable_structs(self, text):
        out = set()
        for m in re.finditer(r"impl\s+(\w+)", text):
            seg = text[m.start():m.start() + 6000]
            nxt = seg.find("\nimpl ", 10)
            if nxt > 0:
                seg = seg[:nxt]
            if "fn from_json" in seg:
                out.add(m.group(1))
        return out

    def is_object_schema(self, sch):
        if not isinstance(sch, dict):
            return False
        return sch.get("type") == "object" or "properties" in sch

    def resolve_ref(self, refname, prop, seen):
        if refname in seen:
            return ("JsonValue", ("json", None))
        target = self.schemas.get(refname)
        if target is None:
            return ("JsonValue", ("json", None))
        if refname in self.existing_decodable:
            path = "crate::model::" + refname
            return (path, ("ref", path))
        if self.is_object_schema(target):
            gn = self.name_map.get(refname)
            if gn is None:
                return ("JsonValue", ("json", None))
            return (gn, ("ref", gn))
        t = target.get("type")
        if t == "array":
            inner_t, inner_d = self.resolve(target.get("items") or {}, prop, seen | {refname})
            return ("Vec<" + inner_t + ">", ("arr", (inner_t, inner_d)))
        if "enum" in target and target.get("enum"):
            v0 = target["enum"][0]
            if isinstance(v0, bool):
                return ("bool", ("bool", None))
            if isinstance(v0, int):
                return ("i64", ("i64", None))
            if isinstance(v0, float):
                return ("String", ("num", None))
            if isinstance(v0, str):
                return self.resolve({"type": "string"}, prop, seen | {refname})
            return ("JsonValue", ("json", None))
        if any(k in target for k in ("oneOf", "anyOf", "allOf")):
            return self.resolve(target, prop, seen | {refname})
        if t in ("string", "integer", "number", "boolean"):
            return self.resolve(target, prop, seen | {refname})
        return ("JsonValue", ("json", None))

    def const_union_prim(self, branches):
        vals = [b.get("const") for b in branches]
        if vals and all(isinstance(v, bool) for v in vals):
            return ("bool", ("bool", None))
        if vals and all(isinstance(v, int) and not isinstance(v, bool) for v in vals):
            return ("i64", ("i64", None))
        if vals and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
            return ("String", ("num", None))
        if vals and all(isinstance(v, str) for v in vals):
            return ("String", ("str", None))
        return ("JsonValue", ("json", None))

    def union_variant_label(self, rust_type, kind):
        if kind == "ref" or kind == "union":
            t = rust_type
            if t.startswith("crate::model::"):
                t = t[len("crate::model::"):]
            if t.startswith("crate::model_generated::"):
                t = t[len("crate::model_generated::"):]
            return sanitize_type(t)
        if kind == "str":
            return "Text"
        if kind == "snow":
            return "Snowflake"
        if kind == "i64":
            return "Integer"
        if kind == "bool":
            return "Bool"
        if kind == "num":
            return "Number"
        return "Raw"

    def make_union(self, branches, prop, seen):
        descs = []
        sig = []
        for b in branches:
            if not isinstance(b, dict):
                return ("JsonValue", ("json", None))
            t, d = self.resolve(b, prop, seen)
            kind = d[0]
            if kind not in ("ref", "union", "str", "snow", "i64", "bool", "num"):
                return ("JsonValue", ("json", None))
            key = (kind, t)
            if key in sig:
                continue
            sig.append(key)
            descs.append((t, d))
        if len(descs) < 2:
            if len(descs) == 1:
                return descs[0][1]
            return ("JsonValue", ("json", None))
        sig_key = tuple(sig)
        existing = self.union_by_sig.get(sig_key)
        if existing is not None:
            return (existing, ("union", existing))
        base = "ModelUnion" + pascal_name(prop)
        name = base
        n = 2
        while name in self.used_union_names or name in self.name_map.values():
            name = base + str(n)
            n += 1
        self.used_union_names.add(name)
        used_v = set()
        variants = []
        for t, d in descs:
            label = self.union_variant_label(t, d[0])
            cand = label
            k = 2
            while cand in used_v:
                cand = label + str(k)
                k += 1
            used_v.add(cand)
            variants.append((cand, t, d))
        self.union_enums.append((name, variants))
        self.union_by_sig[sig_key] = name
        return (name, ("union", name))

    def resolve(self, schema, prop, seen=frozenset()):
        if not isinstance(schema, dict):
            return ("JsonValue", ("json", None))
        ref = schema.get("$ref")
        if ref:
            return self.resolve_ref(ref.split("/")[-1], prop, seen)
        for key in ("oneOf", "anyOf"):
            if key in schema and schema.get(key):
                branches = [b for b in schema[key] if not is_null_branch(b)]
                if len(branches) == 1:
                    return self.resolve(branches[0], prop, seen)
                if branches and all(isinstance(b, dict) and "const" in b for b in branches):
                    return self.const_union_prim(branches)
                if branches and all(isinstance(b, dict) and b.get("type") == "string" for b in branches):
                    return ("String", ("str", None))
                if branches and all(isinstance(b, dict) and b.get("type") == "integer" for b in branches):
                    return ("i64", ("i64", None))
                return self.make_union(branches, prop, seen)
        if "allOf" in schema and schema.get("allOf") is not None:
            branches = schema["allOf"]
            if len(branches) == 1:
                return self.resolve(branches[0], prop, seen)
            return ("JsonValue", ("json", None))
        t = schema.get("type")
        if isinstance(t, list):
            nn = [x for x in t if x != "null"]
            if len(nn) == 1:
                s2 = dict(schema)
                s2["type"] = nn[0]
                return self.resolve(s2, prop, seen)
            return ("JsonValue", ("json", None))
        if t == "string":
            if snow_hint(prop):
                return ("Snowflake", ("snow", None))
            return ("String", ("str", None))
        if t == "integer":
            return ("i64", ("i64", None))
        if t == "number":
            return ("String", ("num", None))
        if t == "boolean":
            return ("bool", ("bool", None))
        if t == "array":
            inner_t, inner_d = self.resolve(schema.get("items") or {}, prop, seen)
            return ("Vec<" + inner_t + ">", ("arr", (inner_t, inner_d)))
        if t == "object":
            ap = schema.get("additionalProperties")
            if isinstance(ap, dict) and ap:
                inner_t, inner_d = self.resolve(ap, prop, seen)
                if inner_d[0] in ("ref", "union", "str", "snow", "i64", "bool", "num"):
                    return ("Vec<(String, " + inner_t + ")>", ("typedmap", (inner_t, inner_d)))
                return ("Vec<(String, JsonValue)>", ("map", None))
            if schema.get("additionalProperties"):
                return ("Vec<(String, JsonValue)>", ("map", None))
            return ("JsonValue", ("json", None))
        if "enum" in schema and schema.get("enum"):
            v0 = schema["enum"][0]
            if isinstance(v0, bool):
                return ("bool", ("bool", None))
            if isinstance(v0, int):
                return ("i64", ("i64", None))
            if isinstance(v0, float):
                return ("String", ("num", None))
            if isinstance(v0, str):
                return self.resolve({"type": "string"}, prop, seen)
        return ("JsonValue", ("json", None))

    def decode_expr(self, dec, var, prop_literal):
        kind, arg = dec
        if kind == "str":
            return "d_str(" + var + ", " + prop_literal + ")"
        if kind == "snow":
            return "d_snow(" + var + ", " + prop_literal + ")"
        if kind == "i64":
            return "d_i64(" + var + ", " + prop_literal + ")"
        if kind == "num":
            return "d_num(" + var + ", " + prop_literal + ")"
        if kind == "bool":
            return "d_bool(" + var + ", " + prop_literal + ")"
        if kind == "json":
            return "d_json(" + var + ", " + prop_literal + ")"
        if kind == "map":
            return "d_map(" + var + ", " + prop_literal + ")"
        if kind == "ref":
            return arg + "::from_json(" + var + ")"
        if kind == "union":
            return arg + "::from_json(" + var + ")"
        if kind == "typedmap":
            inner_t, inner_d = arg
            return "d_typedmap(" + var + ", " + prop_literal + ", |item| " + self.decode_expr(inner_d, "item", prop_literal) + ")"
        if kind == "arr":
            inner_t, inner_d = arg
            return "d_arr(" + var + ", " + prop_literal + ", |item| " + self.decode_expr(inner_d, "item", prop_literal) + ")"
        return "d_json(" + var + ", " + prop_literal + ")"

    def accessor(self, fname, rust_type, dec, optional):
        kind = dec[0]
        ret = "Option<" + rust_type + ">" if optional else rust_type
        if kind in ("str", "num"):
            if optional:
                body = "match &self." + fname + " { Some(v) => Some(v.as_str()), None => None }"
                return "    pub fn " + fname + "(&self) -> Option<&str> { " + body + " }"
            return "    pub fn " + fname + "(&self) -> &str { self." + fname + ".as_str() }"
        if kind in ("snow", "i64", "bool"):
            return "    pub fn " + fname + "(&self) -> " + ret + " { self." + fname + " }"
        if kind == "arr" or kind == "map" or kind == "typedmap":
            elem = rust_type[4:-1] if rust_type.startswith("Vec<") else "JsonValue"
            if optional:
                body = "match &self." + fname + " { Some(v) => Some(v.as_slice()), None => None }"
                return "    pub fn " + fname + "(&self) -> Option<&[" + elem + "]> { " + body + " }"
            return "    pub fn " + fname + "(&self) -> &[" + elem + "] { self." + fname + ".as_slice() }"
        if optional:
            body = "match &self." + fname + " { Some(v) => Some(v), None => None }"
            return "    pub fn " + fname + "(&self) -> Option<&" + rust_type + "> { " + body + " }"
        return "    pub fn " + fname + "(&self) -> &" + rust_type + " { &self." + fname + " }"

MODEL_HELPERS = '''
fn req_decode<T, F>(parent: &JsonValue, name: &str, f: F) -> Result<T, ModelError>
where
    F: Fn(&JsonValue) -> Result<T, ModelError>,
{
    match parent.get(name) {
        Some(v) => f(v),
        None => Err(ModelError::MissingField(String::from(name))),
    }
}

fn opt_decode<T, F>(parent: &JsonValue, name: &str, f: F) -> Result<Option<T>, ModelError>
where
    F: Fn(&JsonValue) -> Result<T, ModelError>,
{
    match parent.get(name) {
        None => Ok(None),
        Some(JsonValue::Null) => Ok(None),
        Some(v) => Ok(Some(f(v)?)),
    }
}

fn d_str(v: &JsonValue, name: &str) -> Result<String, ModelError> {
    match v {
        JsonValue::String(s) => Ok(String::from(s.as_str())),
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_snow(v: &JsonValue, name: &str) -> Result<Snowflake, ModelError> {
    match v {
        JsonValue::String(s) => match s.as_str().parse::<u64>() {
            Ok(n) => Ok(Snowflake::new(n)),
            Err(_) => Err(ModelError::InvalidSnowflake(String::from(name))),
        },
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_i64(v: &JsonValue, name: &str) -> Result<i64, ModelError> {
    match v {
        JsonValue::Number(n) => match n.as_str().parse::<i64>() {
            Ok(x) => Ok(x),
            Err(_) => Err(ModelError::InvalidInteger(String::from(name))),
        },
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_num(v: &JsonValue, name: &str) -> Result<String, ModelError> {
    match v {
        JsonValue::Number(n) => Ok(String::from(n.as_str())),
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_bool(v: &JsonValue, name: &str) -> Result<bool, ModelError> {
    match v {
        JsonValue::Bool(b) => Ok(*b),
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_json(v: &JsonValue, _name: &str) -> Result<JsonValue, ModelError> {
    Ok(v.clone())
}

fn d_map(v: &JsonValue, name: &str) -> Result<Vec<(String, JsonValue)>, ModelError> {
    match v {
        JsonValue::Object(pairs) => Ok(pairs.clone()),
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_arr<T, F>(v: &JsonValue, name: &str, f: F) -> Result<Vec<T>, ModelError>
where
    F: Fn(&JsonValue) -> Result<T, ModelError>,
{
    match v {
        JsonValue::Array(items) => {
            let mut out: Vec<T> = Vec::new();
            for i in 0..items.len() {
                out.push(f(&items[i])?);
            }
            Ok(out)
        }
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_typedmap<T, F>(v: &JsonValue, name: &str, f: F) -> Result<Vec<(String, T)>, ModelError>
where
    F: Fn(&JsonValue) -> Result<T, ModelError>,
{
    match v {
        JsonValue::Object(pairs) => {
            let mut out: Vec<(String, T)> = Vec::new();
            let mut i = 0;
            while i < pairs.len() {
                out.push((pairs[i].0.clone(), f(&pairs[i].1)?));
                i += 1;
            }
            Ok(out)
        }
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}
'''

def gen_models(gen):
    out = []
    out.append("//! Generated model decoders from the official Discord OpenAPI specification")
    out.append("//! (discord/discord-api-spec, specs/openapi.json). Hand-written typed models")
    out.append("//! live in model.rs; this module covers the remaining object schemas with")
    out.append("//! the same from_json convention. Regenerate with scripts/generate_rest.py.")
    out.append("")
    out.append("use crate::model::ModelError;")
    out.append("use crate::{JsonValue, Snowflake};")
    out.append("use std::string::String;")
    out.append("use std::vec::Vec;")
    out.append(MODEL_HELPERS)
    count = 0
    for name, sch in gen.schemas.items():
        if name in gen.existing_decodable:
            continue
        if not gen.is_object_schema(sch):
            continue
        gn = gen.name_map.get(name)
        if gn is None or gn.startswith("crate::"):
            continue
        props = sch.get("properties") or {}
        required = set(sch.get("required") or [])
        out.append("/// Generated from OpenAPI schema " + name + ".")
        out.append("#[derive(Drop)]")
        if not props:
            if sch.get("additionalProperties"):
                out.append("pub struct " + gn + " {")
                out.append("    entries: Vec<(String, JsonValue)>,")
                out.append("}")
                out.append("impl " + gn + " {")
                out.append("    pub fn from_json(root: &JsonValue) -> Result<" + gn + ", ModelError> {")
                out.append("        let entries = d_map(root, \"entries\")?;")
                out.append("        Ok(" + gn + " { entries })")
                out.append("    }")
                out.append("    pub fn entries(&self) -> &[(String, JsonValue)] { self.entries.as_slice() }")
                out.append("}")
            else:
                out.append("pub struct " + gn + " {")
                out.append("    raw: JsonValue,")
                out.append("}")
                out.append("impl " + gn + " {")
                out.append("    pub fn from_json(root: &JsonValue) -> Result<" + gn + ", ModelError> {")
                out.append("        let raw = root.clone();")
                out.append("        Ok(" + gn + " { raw })")
                out.append("    }")
                out.append("    pub fn raw(&self) -> &JsonValue { &self.raw }")
                out.append("}")
            out.append("")
            count += 1
            continue
        fields = []
        used_fields = set()
        for prop, pschema in props.items():
            fname = sanitize_field(prop)
            if not fname:
                continue
            base = fname
            n = 2
            while fname in used_fields:
                fname = base + "_" + str(n)
                n += 1
            used_fields.add(fname)
            rust_type, dec = gen.resolve(pschema, prop)
            optional = (prop not in required) or is_nullable(pschema)
            fields.append((prop, fname, rust_type, dec, optional))
        out.append("pub struct " + gn + " {")
        for prop, fname, rust_type, dec, optional in fields:
            ft = "Option<" + rust_type + ">" if optional else rust_type
            out.append("    " + fname + ": " + ft + ",")
        out.append("}")
        out.append("impl " + gn + " {")
        out.append("    pub fn from_json(root: &JsonValue) -> Result<" + gn + ", ModelError> {")
        for prop, fname, rust_type, dec, optional in fields:
            lit = '"' + prop.replace("\\", "\\\\").replace('"', "\\\"") + '"'
            expr = gen.decode_expr(dec, "v", lit)
            fn_name = "opt_decode" if optional else "req_decode"
            out.append("        let " + fname + " = " + fn_name + "(root, " + lit + ", |v| " + expr + ")?;")
        out.append("        Ok(" + gn + " {")
        for prop, fname, rust_type, dec, optional in fields:
            out.append("            " + fname + ",")
        out.append("        })")
        out.append("    }")
        for prop, fname, rust_type, dec, optional in fields:
            out.append(gen.accessor(fname, rust_type, dec, optional))
        out.append("}")
        out.append("")
        count += 1
    for uname, variants in gen.union_enums:
        out.append("#[derive(Drop)]")
        out.append("pub enum " + uname + " {")
        for vname, t, d in variants:
            out.append("    " + vname + "(" + t + "),")
        out.append("}")
        out.append("impl " + uname + " {")
        out.append("    pub fn from_json(root: &JsonValue) -> Result<" + uname + ", ModelError> {")
        for vname, t, d in variants:
            kind = d[0]
            if kind == "ref" or kind == "union":
                out.append("        match " + t + "::from_json(root) {")
                out.append("            Ok(v) => { return Ok(" + uname + "::" + vname + "(v)); }")
                out.append("            Err(_) => {}")
                out.append("        }")
            elif kind == "str":
                out.append("        match root {")
                out.append("            JsonValue::String(s) => { return Ok(" + uname + "::" + vname + "(String::from(s.as_str()))); }")
                out.append("            _ => {}")
                out.append("        }")
            elif kind == "num":
                out.append("        match root {")
                out.append("            JsonValue::Number(n) => { return Ok(" + uname + "::" + vname + "(String::from(n.as_str()))); }")
                out.append("            _ => {}")
                out.append("        }")
            else:
                helper = {"i64": "d_i64", "bool": "d_bool", "snow": "d_snow"}[kind]
                out.append("        match " + helper + "(root, \"" + uname + "\") {")
                out.append("            Ok(v) => { return Ok(" + uname + "::" + vname + "(v)); }")
                out.append("            Err(_) => {}")
                out.append("        }")
        out.append("        Err(ModelError::WrongType(String::from(\"" + uname + "\")))")
        out.append("    }")
        for vname, t, d in variants:
            kind = d[0]
            mname = snake_name(vname)
            out.append("    pub fn is_" + mname + "(&self) -> bool { match self { " + uname + "::" + vname + "(_) => true, _ => false } }")
            if kind in ("i64", "bool", "snow"):
                out.append("    pub fn as_" + mname + "(&self) -> Option<" + t + "> { match self { " + uname + "::" + vname + "(v) => Some(*v), _ => None } }")
            elif kind in ("str", "num"):
                out.append("    pub fn as_" + mname + "(&self) -> Option<&str> { match self { " + uname + "::" + vname + "(v) => Some(v.as_str()), _ => None } }")
            else:
                out.append("    pub fn as_" + mname + "(&self) -> Option<&" + t + "> { match self { " + uname + "::" + vname + "(v) => Some(v), _ => None } }")
        out.append("}")
        out.append("")
        count += 1
    return "\n".join(out), count

def param_type(name):
    if name == "code" or name.endswith("_token"):
        return "&str"
    if snow_hint(name):
        return "Snowflake"
    return "&str"

def gen_rest(spec):
    out = []
    out.append("//! Generated REST methods from the official Discord OpenAPI specification")
    out.append("//! (discord/discord-api-spec, specs/openapi.json). One api_* method per")
    out.append("//! operation: typed path params, optional query string, optional JSON body,")
    out.append("//! decoded JsonValue (or empty) response. Hand-written typed helpers in")
    out.append("//! rest_api.rs / rest_resources.rs / rest_resources_more.rs remain primary.")
    out.append("//! Regenerate with scripts/generate_rest.py.")
    out.append("")
    out.append("use crate::{ApiFailure, DiscordRest, JsonValue, Snowflake};")
    out.append("use std::string::String;")
    out.append("")
    out.append("impl DiscordRest {")
    used_names = set()
    count = 0
    for path, item in spec.get("paths", {}).items():
        path_params_template = re.findall(r"\{([^}]+)\}", path)
        shared = item.get("parameters") or []
        for method in ("get", "post", "put", "patch", "delete"):
            if method not in item:
                continue
            op = item[method]
            opid_raw = op.get("operationId") or (method + "_" + re.sub(r"[^A-Za-z0-9]+", "_", path).strip("_"))
            mname = "api_" + sanitize_field(opid_raw)
            base_name = mname
            n = 2
            while mname in used_names:
                mname = base_name + "_" + str(n)
                n += 1
            used_names.add(mname)
            params = {}
            order = []
            for p in list(shared) + list(op.get("parameters") or []):
                key = (p.get("name"), p.get("in"))
                if key not in params:
                    order.append(key)
                params[key] = p
            merged = [params[k] for k in order]
            has_query = any(p.get("in") == "query" for p in merged)
            has_body = "requestBody" in op
            sig = ["&self"]
            arg_names = []
            for pname in path_params_template:
                rn = sanitize_field(pname)
                sig.append(rn + ": " + param_type(pname))
                arg_names.append(rn)
            if has_query:
                sig.append("query: &str")
            if has_body:
                sig.append("body: Option<&str>")
            fmt_path = re.sub(r"\{[^}]+\}", "{}", path)
            codes = sorted([c for c in (op.get("responses") or {}).keys()], key=lambda c: (len(c), c))
            has_content = False
            for c in codes:
                if c.startswith("2") and (op["responses"][c] or {}).get("content"):
                    has_content = True
                    break
            out.append("    /// " + method.upper() + " " + path + " - " + opid_raw + " (generated from official OpenAPI).")
            out.append("    pub fn " + mname + "(" + ", ".join(sig) + ") -> Result<" + ("JsonValue" if has_content else "()") + ", ApiFailure> {")
            if arg_names:
                out.append("        let route = format!(\"" + fmt_path + "\", " + ", ".join(arg_names) + ");")
            else:
                out.append("        let route = String::from(\"" + path + "\");")
            if has_query:
                out.append("        let route = if query.len() > 0 { let mut r = route; r.push_str(\"?\"); r.push_str(query); r } else { route };")
            body_arg = "body" if has_body else "None"
            fn_name = "request_json" if has_content else "request_empty"
            out.append("        self." + fn_name + "(\"" + method.upper() + "\", route.as_str(), " + body_arg + ")")
            out.append("    }")
            out.append("")
            count += 1
    out.append("}")
    return "\n".join(out), count


def pascal_name(name):
    parts = re.split(r"[^A-Za-z0-9]+", name)
    out = ""
    for p in parts:
        if not p:
            continue
        out += p[0].upper() + p[1:]
    if not out:
        out = "Op"
    if out[0].isdigit():
        out = "Op" + out
    if out in KEYWORDS:
        out += "_"
    return out

def json_literal(name):
    return '"' + name.replace("\\", "\\\\").replace('"', '\\"') + '"'

def snake_name(name):
    out = ""
    i = 0
    while i < len(name):
        ch = name[i]
        if ch.isupper() and i > 0:
            prev = name[i - 1]
            nxt = name[i + 1] if i + 1 < len(name) else ""
            if (not prev.isupper()) or (nxt != "" and nxt.islower()):
                out += "_"
        out += ch.lower()
        i += 1
    if not out:
        out = "value"
    if out[0].isdigit():
        out = "v_" + out
    if out in KEYWORDS:
        out += "_"
    return out

DECODE_HELPERS = '''
fn opt_decode<T, F>(parent: &JsonValue, name: &str, f: F) -> Result<Option<T>, ModelError>
where
    F: Fn(&JsonValue) -> Result<T, ModelError>,
{
    match parent.get(name) {
        None => Ok(None),
        Some(JsonValue::Null) => Ok(None),
        Some(v) => Ok(Some(f(v)?)),
    }
}

fn d_str(v: &JsonValue, name: &str) -> Result<String, ModelError> {
    match v {
        JsonValue::String(s) => Ok(String::from(s.as_str())),
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_snow(v: &JsonValue, name: &str) -> Result<Snowflake, ModelError> {
    match v {
        JsonValue::String(s) => match s.as_str().parse::<u64>() {
            Ok(n) => Ok(Snowflake::new(n)),
            Err(_) => Err(ModelError::InvalidSnowflake(String::from(name))),
        },
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_i64(v: &JsonValue, name: &str) -> Result<i64, ModelError> {
    match v {
        JsonValue::Number(n) => match n.as_str().parse::<i64>() {
            Ok(x) => Ok(x),
            Err(_) => Err(ModelError::InvalidInteger(String::from(name))),
        },
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_num(v: &JsonValue, name: &str) -> Result<String, ModelError> {
    match v {
        JsonValue::Number(n) => Ok(String::from(n.as_str())),
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_bool(v: &JsonValue, name: &str) -> Result<bool, ModelError> {
    match v {
        JsonValue::Bool(b) => Ok(*b),
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_json(v: &JsonValue) -> Result<JsonValue, ModelError> {
    Ok(v.clone())
}

fn d_arr<T, F>(v: &JsonValue, name: &str, f: F) -> Result<Vec<T>, ModelError>
where
    F: Fn(&JsonValue) -> Result<T, ModelError>,
{
    match v {
        JsonValue::Array(items) => {
            let mut out: Vec<T> = Vec::new();
            let mut index: usize = 0;
            while index < items.len() {
                out.push(f(&items[index])?);
                index += 1;
            }
            Ok(out)
        }
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}

fn d_map<T, F>(v: &JsonValue, name: &str, f: F) -> Result<Vec<(String, T)>, ModelError>
where
    F: Fn(&JsonValue) -> Result<T, ModelError>,
{
    match v {
        JsonValue::Object(pairs) => {
            let mut out: Vec<(String, T)> = Vec::new();
            let mut index: usize = 0;
            while index < pairs.len() {
                out.push((pairs[index].0.clone(), f(&pairs[index].1)?));
                index += 1;
            }
            Ok(out)
        }
        _ => Err(ModelError::WrongType(String::from(name))),
    }
}
'''

QUERY_HELPERS = '''
pub fn query_separator(out: &mut String) {
    if out.len() > 0 {
        out.push('&');
    }
}

pub fn query_hex(n: u8) -> char {
    if n < 10 {
        (b'0' + n) as char
    } else {
        (b'A' + (n - 10)) as char
    }
}

pub fn query_encode(out: &mut String, value: &str) {
    let bytes = value.as_bytes();
    let mut index: usize = 0;
    while index < bytes.len() {
        let b = bytes[index];
        let unreserved = (b >= b'A' && b <= b'Z') || (b >= b'a' && b <= b'z') || (b >= b'0' && b <= b'9') || b == b'-' || b == b'_' || b == b'.' || b == b'~';
        if unreserved {
            out.push(core::char::from_u32(b as u32).unwrap());
        } else {
            out.push('%');
            out.push(query_hex(b >> 4));
            out.push(query_hex(b & 15));
        }
        index += 1;
    }
}

pub fn query_append_str(out: &mut String, key: &str, value: &Option<String>) {
    match value {
        Some(v) => {
            query_separator(out);
            query_encode(out, key);
            out.push('=');
            query_encode(out, v.as_str());
        }
        None => {}
    }
}

pub fn query_append_snow(out: &mut String, key: &str, value: &Option<Snowflake>) {
    match value {
        Some(v) => {
            query_separator(out);
            query_encode(out, key);
            out.push('=');
            out.push_str(v.to_string().as_str());
        }
        None => {}
    }
}

pub fn query_append_i64(out: &mut String, key: &str, value: &Option<i64>) {
    match value {
        Some(v) => {
            query_separator(out);
            query_encode(out, key);
            out.push('=');
            out.push_str(v.to_string().as_str());
        }
        None => {}
    }
}

pub fn query_append_bool(out: &mut String, key: &str, value: &Option<bool>) {
    match value {
        Some(v) => {
            query_separator(out);
            query_encode(out, key);
            out.push('=');
            if *v {
                out.push_str("true");
            } else {
                out.push_str("false");
            }
        }
        None => {}
    }
}

pub fn query_append_str_list(out: &mut String, key: &str, value: &Option<Vec<String>>) {
    match value {
        Some(items) => {
            let mut index: usize = 0;
            while index < items.len() {
                query_separator(out);
                query_encode(out, key);
                out.push('=');
                query_encode(out, items[index].as_str());
                index += 1;
            }
        }
        None => {}
    }
}

pub fn query_append_i64_list(out: &mut String, key: &str, value: &Option<Vec<i64>>) {
    match value {
        Some(items) => {
            let mut index: usize = 0;
            while index < items.len() {
                query_separator(out);
                query_encode(out, key);
                out.push('=');
                out.push_str(items[index].to_string().as_str());
                index += 1;
            }
        }
        None => {}
    }
}

pub fn decode_vec<T, F>(value: &JsonValue, f: F) -> Result<Vec<T>, ApiFailure>
where
    F: Fn(&JsonValue) -> Result<T, ModelError>,
{
    match value {
        JsonValue::Array(items) => {
            let mut out: Vec<T> = Vec::new();
            let mut index: usize = 0;
            while index < items.len() {
                out.push(f(&items[index]).map_err(|e| ApiFailure::InvalidModel(e))?);
                index += 1;
            }
            Ok(out)
        }
        _ => Err(ApiFailure::InvalidModel(ModelError::WrongType(String::from("array")))),
    }
}
'''

def is_struct_schema(sch):
    return isinstance(sch, dict) and (sch.get("type") == "object" or "properties" in sch) and isinstance(sch.get("properties"), dict) and len(sch.get("properties")) > 0

class TypedGen:
    def __init__(self, base, spec):
        self.base = base
        self.spec = spec
        self.schemas = base.schemas
        self.req_names = {}
        self.used_types = set()
        self.inline_keys = {}
        self.structs = []
        self.ops = []
        self.used_query = set()
        self.unions = []
        self.union_by_sig = {}
        self.variants_by_sig = {}
        self.prepare()

    def walk_refs(self, x, out):
        if isinstance(x, dict):
            r = x.get("$ref")
            if isinstance(r, str):
                out.add(r.split("/")[-1])
            for v in x.values():
                self.walk_refs(v, out)
        elif isinstance(x, list):
            for i in x:
                self.walk_refs(i, out)

    def is_inline_body(self, sch):
        return isinstance(sch, dict) and "$ref" not in sch and is_struct_schema(sch) and "oneOf" not in sch and "anyOf" not in sch and "allOf" not in sch

    def unique_type(self, base_name):
        t = base_name
        n = 2
        while t in self.used_types:
            t = base_name + str(n)
            n += 1
        self.used_types.add(t)
        return t

    def prepare(self):
        used = set()
        for path, item in self.spec.get("paths", {}).items():
            path_params = re.findall(r"\{([^}]+)\}", path)
            shared = item.get("parameters") or []
            for method in ("get", "post", "put", "patch", "delete"):
                if method not in item:
                    continue
                op = item[method]
                raw = op.get("operationId") or (method + "_" + re.sub(r"[^A-Za-z0-9]+", "_", path).strip("_"))
                mname = "api_" + sanitize_field(raw)
                bname = mname
                n = 2
                while mname in used:
                    mname = bname + "_" + str(n)
                    n += 1
                used.add(mname)
                params = {}
                order = []
                for p in list(shared) + list(op.get("parameters") or []):
                    key = (p.get("name"), p.get("in"))
                    if key not in params:
                        order.append(key)
                    params[key] = p
                merged = [params[k] for k in order]
                qparams = [p for p in merged if p.get("in") == "query"]
                body_schema = None
                rb = op.get("requestBody")
                if rb is not None:
                    content = rb.get("content") or {}
                    for ct in ("application/json", "multipart/form-data", "application/x-www-form-urlencoded"):
                        if ct in content and content[ct].get("schema") is not None:
                            body_schema = content[ct]["schema"]
                            break
                    if body_schema is None:
                        for ct, c in content.items():
                            if isinstance(c, dict) and c.get("schema") is not None:
                                body_schema = c["schema"]
                                break
                entry = {
                    "path": path, "method": method, "raw": raw, "mname": mname,
                    "path_params": path_params, "query": qparams, "body": body_schema,
                    "op": op,
                }
                if body_schema is not None and self.is_inline_body(body_schema):
                    tname = self.unique_type("Req" + pascal_name(raw) + "Body")
                    key = "__inline__" + mname
                    self.req_names[key] = tname
                    self.inline_keys[key] = (tname, body_schema)
                    entry["inline_key"] = key
                self.ops.append(entry)
        refs = set()
        for o in self.ops:
            if o["body"] is not None:
                self.walk_refs(o["body"], refs)
        for k, (_, s) in self.inline_keys.items():
            self.walk_refs(s, refs)
        seen = set()
        stack = list(refs)
        while stack:
            n = stack.pop()
            if n in seen or n not in self.schemas:
                continue
            seen.add(n)
            out = set()
            self.walk_refs(self.schemas[n], out)
            stack.extend(out)
        for name in sorted(seen):
            if is_struct_schema(self.schemas[name]):
                self.req_names[name] = self.unique_type("Req" + sanitize_type(name))
        for name in sorted(seen):
            if is_struct_schema(self.schemas[name]):
                self.structs.append((self.req_names[name], self.schemas[name], name))
        for key, (tname, sch) in self.inline_keys.items():
            self.structs.append((tname, sch, key))

    def prim(self, k):
        t = {"str": "String", "snow": "Snowflake", "bool": "bool", "i64": "i64", "num": "String", "json": "JsonValue"}[k]
        return {"k": k, "t": t}

    def desc_sig(self, d):
        if d["k"] == "ref":
            return ("ref", d["t"])
        return (d["k"],)

    def union_variant_name(self, desc, used):
        k = desc["k"]
        if k == "ref":
            base = desc["t"]
            if base.startswith("Req"):
                base = base[3:]
            name = sanitize_type(base)
        elif k == "str":
            name = "Text"
        elif k == "snow":
            name = "Snowflake"
        elif k == "i64":
            name = "Integer"
        elif k == "bool":
            name = "Bool"
        elif k == "num":
            name = "Number"
        else:
            name = "Raw"
        cand = name
        n = 2
        while cand in used:
            cand = name + str(n)
            n += 1
        used.add(cand)
        return cand

    def make_union(self, branches, prop, struct_key, seen):
        descs = []
        sig = []
        for b in branches:
            d = self.resolve(b, prop, struct_key, seen)
            if d["k"] not in ("ref", "str", "snow", "i64", "bool", "num"):
                return self.prim("json")
            s = self.desc_sig(d)
            if s in sig:
                continue
            sig.append(s)
            descs.append(d)
        if len(descs) == 0:
            return self.prim("json")
        if len(descs) == 1:
            return descs[0]
        key = tuple(sig)
        if key in self.union_by_sig:
            return {"k": "union", "t": self.union_by_sig[key], "variants": self.variants_by_sig[key]}
        ctx = ""
        if struct_key:
            ctx = pascal_name(struct_key.replace("__inline__", ""))
        name = self.unique_type("ReqUnion" + ctx + pascal_name(prop))
        used = set()
        variants = []
        for d in descs:
            variants.append((self.union_variant_name(d, used), d))
        self.unions.append((name, variants))
        self.union_by_sig[key] = name
        self.variants_by_sig[key] = variants
        return {"k": "union", "t": name, "variants": variants}

    def resolve(self, sch, prop, struct_key, seen):
        if not isinstance(sch, dict):
            return self.prim("json")
        ref = sch.get("$ref")
        if isinstance(ref, str):
            return self.resolve_ref(ref.split("/")[-1], prop, struct_key, seen)
        for key in ("oneOf", "anyOf"):
            if sch.get(key):
                branches = [b for b in sch[key] if not is_null_branch(b)]
                if len(branches) == 1:
                    return self.resolve(branches[0], prop, struct_key, seen)
                if branches and all(isinstance(b, dict) and "const" in b for b in branches):
                    v0 = branches[0]["const"]
                    if isinstance(v0, bool):
                        return self.prim("bool")
                    if isinstance(v0, int):
                        return self.prim("i64")
                    if isinstance(v0, str):
                        return self.prim("str")
                if branches and all(isinstance(b, dict) and b.get("type") == "string" for b in branches):
                    return self.prim("str")
                if branches and all(isinstance(b, dict) and b.get("type") == "integer" for b in branches):
                    return self.prim("i64")
                return self.make_union(branches, prop, struct_key, seen)
        if sch.get("allOf"):
            branches = [b for b in sch["allOf"] if not is_null_branch(b)]
            if len(branches) == 1:
                return self.resolve(branches[0], prop, struct_key, seen)
            return self.prim("json")
        t = sch.get("type")
        if isinstance(t, list):
            nn = [x for x in t if x != "null"]
            if len(nn) == 1:
                s2 = dict(sch)
                s2["type"] = nn[0]
                return self.resolve(s2, prop, struct_key, seen)
            return self.prim("json")
        if t == "string":
            if sch.get("format") == "snowflake" or snow_hint(prop):
                return self.prim("snow")
            return self.prim("str")
        if t == "integer":
            return self.prim("i64")
        if t == "number":
            return self.prim("num")
        if t == "boolean":
            return self.prim("bool")
        if t == "array":
            elem = self.resolve(sch.get("items") or {}, prop, struct_key, seen)
            if elem["k"] in ("arr", "map"):
                elem = self.prim("json")
            return {"k": "arr", "t": "Vec<" + elem["t"] + ">", "elem": elem}
        if t == "object" or "properties" in sch:
            ap = sch.get("additionalProperties")
            if isinstance(ap, dict) and ap:
                val = self.resolve(ap, prop, struct_key, seen)
                if val["k"] in ("arr", "map", "ref", "union"):
                    val = self.prim("json")
                return {"k": "map", "t": "Vec<(String, " + val["t"] + ")>", "val": val}
            if ap is True:
                val = self.prim("json")
                return {"k": "map", "t": "Vec<(String, JsonValue)>", "val": val}
            return self.prim("json")
        return self.prim("json")

    def resolve_ref(self, refname, prop, struct_key, seen):
        if refname == struct_key or refname in seen:
            return self.prim("json")
        target = self.schemas.get(refname)
        if target is None:
            return self.prim("json")
        if refname == "SnowflakeType" or (target.get("format") == "snowflake" and not is_struct_schema(target)):
            return self.prim("snow")
        if is_struct_schema(target):
            if refname in self.req_names:
                tname = self.req_names[refname]
                return {"k": "ref", "t": tname, "name": tname}
            return self.prim("json")
        return self.resolve(target, prop, struct_key, seen | {refname})

    def setter_info(self, desc):
        k = desc["k"]
        if k == "str" or k == "num":
            return "&str", "String::from(value)"
        if k == "snow":
            return "Snowflake", "value"
        if k == "i64":
            return "i64", "value"
        if k == "bool":
            return "bool", "value"
        return desc["t"], "value"

    def emit_elem(self, desc, var, out_var):
        k = desc["k"]
        if k == "str":
            return ["super::json::string(&mut " + out_var + ", " + var + ".as_str());"]
        if k == "num":
            return [out_var + ".push_str(" + var + ".as_str());"]
        if k == "snow":
            return ["super::json::string(&mut " + out_var + ", " + var + ".to_string().as_str());"]
        if k == "i64":
            return [out_var + ".push_str(" + var + ".to_string().as_str());"]
        if k == "bool":
            return ["if *" + var + " {", "    " + out_var + ".push_str(\"true\");", "} else {", "    " + out_var + ".push_str(\"false\");", "}"]
        if k == "json":
            return [var + ".to_json(&mut " + out_var + ");"]
        if k == "ref" or k == "union":
            return [out_var + ".push_str(" + var + ".to_json().as_str());"]
        return [var + ".to_json(&mut " + out_var + ");"]

    def emit_value(self, desc, out_var, v, pad="    "):
        k = desc["k"]
        if k == "str":
            return ["super::json::string(&mut " + out_var + ", " + v + ".as_str());"]
        if k == "num":
            return [out_var + ".push_str(" + v + ".as_str());"]
        if k == "snow":
            return ["super::json::string(&mut " + out_var + ", " + v + ".to_string().as_str());"]
        if k == "i64":
            return [out_var + ".push_str(" + v + ".to_string().as_str());"]
        if k == "bool":
            return ["if *" + v + " {", pad + out_var + ".push_str(\"true\");", "} else {", pad + out_var + ".push_str(\"false\");", "}"]
        if k == "json":
            return [v + ".to_json(&mut " + out_var + ");"]
        if k == "ref" or k == "union":
            return [out_var + ".push_str(" + v + ".to_json().as_str());"]
        if k == "arr":
            elem_lines = self.emit_elem(desc["elem"], "item", out_var)
            lines = [
                out_var + ".push('[');",
                "let mut first_item = true;",
                "for item in " + v + ".as_slice() {",
                pad + "if !first_item { " + out_var + ".push(','); }",
                pad + "first_item = false;",
            ]
            for l in elem_lines:
                lines.append(pad + l)
            lines += ["}", out_var + ".push(']');"]
            return lines
        if k == "map":
            val = desc["val"]
            vk = val["k"]
            if vk == "str":
                val_lines = ["super::json::string(&mut " + out_var + ", entry.1.as_str());"]
            elif vk == "num":
                val_lines = [out_var + ".push_str(entry.1.as_str());"]
            elif vk == "snow":
                val_lines = ["super::json::string(&mut " + out_var + ", entry.1.to_string().as_str());"]
            elif vk == "i64":
                val_lines = [out_var + ".push_str(entry.1.to_string().as_str());"]
            elif vk == "bool":
                val_lines = ["if *entry.1 {", pad + out_var + ".push_str(\"true\");", "} else {", pad + out_var + ".push_str(\"false\");", "}"]
            else:
                val_lines = ["entry.1.to_json(&mut " + out_var + ");"]
            lines = [
                out_var + ".push('{');",
                "let mut first_entry = true;",
                "for entry in " + v + ".as_slice() {",
                pad + "if !first_entry { " + out_var + ".push(','); }",
                pad + "first_entry = false;",
                pad + "super::json::string(&mut " + out_var + ", entry.0.as_str());",
                pad + out_var + ".push(':');",
            ]
            for l in val_lines:
                lines.append(pad + l)
            lines += ["}", out_var + ".push('}');"]
            return lines
        return []

    def decode_req(self, desc, var, lit):
        k = desc["k"]
        if k == "str":
            return "d_str(" + var + ", " + lit + ")"
        if k == "snow":
            return "d_snow(" + var + ", " + lit + ")"
        if k == "i64":
            return "d_i64(" + var + ", " + lit + ")"
        if k == "num":
            return "d_num(" + var + ", " + lit + ")"
        if k == "bool":
            return "d_bool(" + var + ", " + lit + ")"
        if k == "json":
            return "d_json(" + var + ")"
        if k == "ref" or k == "union":
            return desc["t"] + "::from_json(" + var + ")"
        if k == "arr":
            return "d_arr(" + var + ", " + lit + ", |item| " + self.decode_req(desc["elem"], "item", lit) + ")"
        if k == "map":
            return "d_map(" + var + ", " + lit + ", |item| " + self.decode_req(desc["val"], "item", lit) + ")"
        return "d_json(" + var + ")"

    def emit_struct(self, tname, schema, key):
        out = []
        props = schema.get("properties") or {}
        fields = []
        used = set()
        for prop, ps in props.items():
            fname = sanitize_field(prop)
            if not fname:
                continue
            b = fname
            n = 2
            while fname in used:
                fname = b + "_" + str(n)
                n += 1
            used.add(fname)
            desc = self.resolve(ps, prop, key, frozenset())
            fields.append((prop, fname, desc))
        out.append("#[derive(Drop)]")
        out.append("pub struct " + tname + " {")
        for prop, fname, desc in fields:
            out.append("    " + fname + ": Option<" + desc["t"] + ">,")
        out.append("}")
        out.append("impl " + tname + " {")
        out.append("    pub fn new() -> " + tname + " {")
        out.append("        " + tname + " {")
        for prop, fname, desc in fields:
            out.append("            " + fname + ": None,")
        out.append("        }")
        out.append("    }")
        for prop, fname, desc in fields:
            arg_type, conv = self.setter_info(desc)
            k = desc["k"]
            out.append("    pub fn set_" + fname + "(&mut self, value: " + arg_type + ") { self." + fname + " = Some(" + conv + "); }")
            if k == "str" or k == "num":
                out.append("    pub fn " + fname + "(&self) -> Option<&str> { match &self." + fname + " { Some(v) => Some(v.as_str()), None => None } }")
            elif k == "snow" or k == "i64" or k == "bool":
                out.append("    pub fn " + fname + "(&self) -> Option<" + desc["t"] + "> { match &self." + fname + " { Some(v) => Some(*v), None => None } }")
            else:
                out.append("    pub fn " + fname + "(&self) -> Option<&" + desc["t"] + "> { match &self." + fname + " { Some(v) => Some(v), None => None } }")
        out.append("    pub fn to_json(&self) -> String {")
        out.append("        let mut out = String::from(\"{\");")
        out.append("        let mut first = true;")
        for prop, fname, desc in fields:
            lit = json_literal(prop)
            out.append("        match &self." + fname + " {")
            out.append("            Some(v) => {")
            out.append("                super::json::key(&mut out, " + lit + ", &mut first);")
            for line in self.emit_value(desc, "out", "v", "                "):
                out.append("                " + line)
            out.append("            }")
            out.append("            None => {}")
            out.append("        }")
        out.append("        out.push('}');")
        out.append("        out")
        out.append("    }")
        out.append("    pub fn from_json(root: &JsonValue) -> Result<" + tname + ", ModelError> {")
        for prop, fname, desc in fields:
            lit = json_literal(prop)
            out.append("        let " + fname + " = opt_decode(root, " + lit + ", |v| " + self.decode_req(desc, "v", lit) + ")?;")
        out.append("        Ok(" + tname + " {")
        for prop, fname, desc in fields:
            out.append("            " + fname + ",")
        out.append("        })")
        out.append("    }")
        out.append("}")
        out.append("")
        return out

    def query_kind(self, sch, pname):
        if not isinstance(sch, dict):
            return "str"
        ref = sch.get("$ref")
        if isinstance(ref, str):
            rn = ref.split("/")[-1]
            if rn == "SnowflakeType":
                return "snow"
            target = self.schemas.get(rn)
            if target is None:
                return "str"
            return self.query_kind(target, pname)
        t = sch.get("type")
        if isinstance(t, list):
            nn = [x for x in t if x != "null"]
            if len(nn) == 1:
                s2 = dict(sch)
                s2["type"] = nn[0]
                return self.query_kind(s2, pname)
            return "str"
        if t == "array":
            inner = self.query_kind(sch.get("items") or {}, pname)
            if inner == "i64":
                return "i64_list"
            return "str_list"
        if t == "integer":
            return "i64"
        if t == "boolean":
            return "bool"
        if t == "string":
            if sch.get("format") == "snowflake" or snow_hint(pname):
                return "snow"
            return "str"
        return "str"

    def unique_query_name(self, base_name):
        t = base_name
        n = 2
        while t in self.used_query:
            t = base_name + str(n)
            n += 1
        self.used_query.add(t)
        return t

    def emit_query_struct(self, op):
        out = []
        fields = []
        used = set()
        for p in op["query"]:
            pname = p.get("name") or ""
            fname = sanitize_field(pname)
            if not fname:
                continue
            b = fname
            n = 2
            while fname in used:
                fname = b + "_" + str(n)
                n += 1
            used.add(fname)
            kind = self.query_kind(p.get("schema") or {}, pname)
            fields.append((pname, fname, kind))
        if not fields:
            return None, []
        qname = self.unique_query_name(pascal_name(op["raw"]) + "Query")
        out.append("#[derive(Drop)]")
        out.append("pub struct " + qname + " {")
        for pname, fname, kind in fields:
            t = {"str": "String", "snow": "Snowflake", "i64": "i64", "bool": "bool", "str_list": "Vec<String>", "i64_list": "Vec<i64>"}[kind]
            out.append("    " + fname + ": Option<" + t + ">,")
        out.append("}")
        out.append("impl " + qname + " {")
        out.append("    pub fn new() -> " + qname + " {")
        out.append("        " + qname + " {")
        for pname, fname, kind in fields:
            out.append("            " + fname + ": None,")
        out.append("        }")
        out.append("    }")
        for pname, fname, kind in fields:
            if kind == "str":
                arg = "&str"
                conv = "String::from(value)"
                getter = "    pub fn " + fname + "(&self) -> Option<&str> { match &self." + fname + " { Some(v) => Some(v.as_str()), None => None } }"
                helper = "query_append_str"
            elif kind == "num":
                arg = "&str"
                conv = "String::from(value)"
                getter = "    pub fn " + fname + "(&self) -> Option<&str> { match &self." + fname + " { Some(v) => Some(v.as_str()), None => None } }"
                helper = "query_append_str"
            elif kind == "snow":
                arg = "Snowflake"
                conv = "value"
                getter = "    pub fn " + fname + "(&self) -> Option<Snowflake> { match &self." + fname + " { Some(v) => Some(*v), None => None } }"
                helper = "query_append_snow"
            elif kind == "i64":
                arg = "i64"
                conv = "value"
                getter = "    pub fn " + fname + "(&self) -> Option<i64> { match &self." + fname + " { Some(v) => Some(*v), None => None } }"
                helper = "query_append_i64"
            elif kind == "bool":
                arg = "bool"
                conv = "value"
                getter = "    pub fn " + fname + "(&self) -> Option<bool> { match &self." + fname + " { Some(v) => Some(*v), None => None } }"
                helper = "query_append_bool"
            elif kind == "str_list":
                arg = "Vec<String>"
                conv = "value"
                getter = "    pub fn " + fname + "(&self) -> Option<&Vec<String>> { match &self." + fname + " { Some(v) => Some(v), None => None } }"
                helper = "query_append_str_list"
            else:
                arg = "Vec<i64>"
                conv = "value"
                getter = "    pub fn " + fname + "(&self) -> Option<&Vec<i64>> { match &self." + fname + " { Some(v) => Some(v), None => None } }"
                helper = "query_append_i64_list"
            out.append("    pub fn set_" + fname + "(&mut self, value: " + arg + ") { self." + fname + " = Some(" + conv + "); }")
            out.append(getter)
        out.append("    pub fn to_query(&self) -> String {")
        out.append("        let mut out = String::new();")
        for pname, fname, kind in fields:
            helper = {
                "str": "query_append_str", "num": "query_append_str", "snow": "query_append_snow",
                "i64": "query_append_i64", "bool": "query_append_bool",
                "str_list": "query_append_str_list", "i64_list": "query_append_i64_list",
            }[kind]
            out.append("        " + helper + "(&mut out, " + json_literal(pname) + ", &self." + fname + ");")
        out.append("        out")
        out.append("    }")
        out.append("}")
        out.append("")
        return qname, out

    def resolve_body(self, op):
        if op["body"] is None:
            return None
        if op.get("inline_key") is not None:
            tname = self.req_names[op["inline_key"]]
            return {"k": "ref", "t": tname, "name": tname}
        return self.resolve(op["body"], "body", "", frozenset())

    def body_param_type(self, desc):
        k = desc["k"]
        if k == "str" or k == "num":
            return "&str"
        if k == "snow":
            return "Snowflake"
        if k == "i64":
            return "i64"
        if k == "bool":
            return "bool"
        if k == "json":
            return "&JsonValue"
        if k == "ref" or k == "union":
            return "&" + desc["t"]
        if k == "arr":
            return "&" + desc["t"]
        if k == "map":
            return "&" + desc["t"]
        return "&JsonValue"

    def body_serialize(self, desc):
        k = desc["k"]
        out = []
        if k == "ref" or k == "union":
            out.append("        let body_text = body.to_json();")
        elif k == "json":
            out.append("        let mut body_text = String::new();")
            out.append("        body.to_json(&mut body_text);")
        elif k == "str":
            out.append("        let mut body_text = String::new();")
            out.append("        JsonValue::String(String::from(body)).to_json(&mut body_text);")
        elif k == "num":
            out.append("        let mut body_text = String::new();")
            out.append("        JsonValue::Number(String::from(body)).to_json(&mut body_text);")
        elif k == "i64":
            out.append("        let body_text = body.to_string();")
        elif k == "bool":
            out.append("        let body_text = if body { String::from(\"true\") } else { String::from(\"false\") };")
        elif k == "snow":
            out.append("        let mut body_text = String::new();")
            out.append("        JsonValue::String(body.to_string()).to_json(&mut body_text);")
        elif k == "arr":
            elem = desc["elem"]
            out.append("        let mut body_text = String::from(\"[\");")
            out.append("        let mut first_item = true;")
            out.append("        for item in body.as_slice() {")
            out.append("            if !first_item { body_text.push(','); }")
            out.append("            first_item = false;")
            ek = elem["k"]
            if ek == "ref" or ek == "union":
                out.append("            body_text.push_str(item.to_json().as_str());")
            elif ek == "json":
                out.append("            item.to_json(&mut body_text);")
            elif ek == "str":
                out.append("            JsonValue::String(item.clone()).to_json(&mut body_text);")
            elif ek == "num":
                out.append("            body_text.push_str(item.as_str());")
            elif ek == "snow":
                out.append("            JsonValue::String(item.to_string()).to_json(&mut body_text);")
            elif ek == "i64":
                out.append("            body_text.push_str(item.to_string().as_str());")
            elif ek == "bool":
                out.append("            if *item { body_text.push_str(\"true\"); } else { body_text.push_str(\"false\"); }")
            out.append("        }")
            out.append("        body_text.push(']');")
        elif k == "map":
            out.append("        let mut body_text = String::from(\"{\");")
            out.append("        let mut first_entry = true;")
            out.append("        for entry in body.as_slice() {")
            out.append("            if !first_entry { body_text.push(','); }")
            out.append("            first_entry = false;")
            out.append("            JsonValue::String(entry.0.clone()).to_json(&mut body_text);")
            out.append("            body_text.push(':');")
            vk = desc["val"]["k"]
            if vk == "str":
                out.append("            JsonValue::String(entry.1.clone()).to_json(&mut body_text);")
            elif vk == "num":
                out.append("            body_text.push_str(entry.1.as_str());")
            elif vk == "snow":
                out.append("            JsonValue::String(entry.1.to_string()).to_json(&mut body_text);")
            elif vk == "i64":
                out.append("            body_text.push_str(entry.1.to_string().as_str());")
            elif vk == "bool":
                out.append("            if *entry.1 { body_text.push_str(\"true\"); } else { body_text.push_str(\"false\"); }")
            else:
                out.append("            entry.1.to_json(&mut body_text);")
            out.append("        }")
            out.append("        body_text.push('}');")
        return out

    def resolve_response(self, op):
        responses = op["op"].get("responses") or {}
        codes = sorted([c for c in responses.keys() if c.startswith("2")], key=lambda c: (len(c), c))
        schema = None
        for c in codes:
            r = responses[c] or {}
            content = r.get("content") or {}
            if not content:
                continue
            if "application/json" in content and content["application/json"].get("schema") is not None:
                schema = content["application/json"]["schema"]
                break
            for ct, cc in content.items():
                if isinstance(cc, dict) and cc.get("schema") is not None:
                    schema = cc["schema"]
                    break
            if schema is not None:
                break
        if schema is None:
            return {"kind": "unit"}
        return self.resolve_resp(schema, frozenset())

    def resolve_resp(self, sch, seen):
        if not isinstance(sch, dict):
            return {"kind": "json"}
        ref = sch.get("$ref")
        if isinstance(ref, str):
            rn = ref.split("/")[-1]
            if rn in seen:
                return {"kind": "json"}
            target = self.schemas.get(rn)
            if target is None:
                return {"kind": "json"}
            if self.base.is_object_schema(target):
                if rn in self.base.existing_decodable:
                    return {"kind": "model", "t": "crate::model::" + rn, "name": rn}
                gn = self.base.name_map.get(rn)
                if gn is not None and not gn.startswith("crate::"):
                    return {"kind": "gen", "t": "crate::model_generated::" + gn, "name": gn}
                return {"kind": "json"}
            return self.resolve_resp(target, seen | {rn})
        for k in ("oneOf", "anyOf"):
            if sch.get(k):
                br = [b for b in sch[k] if not is_null_branch(b)]
                if len(br) == 1:
                    return self.resolve_resp(br[0], seen)
                return {"kind": "json"}
        if sch.get("allOf"):
            br = [b for b in sch["allOf"] if not is_null_branch(b)]
            if len(br) == 1:
                return self.resolve_resp(br[0], seen)
            return {"kind": "json"}
        t = sch.get("type")
        if isinstance(t, list):
            nn = [x for x in t if x != "null"]
            if len(nn) == 1:
                s2 = dict(sch)
                s2["type"] = nn[0]
                return self.resolve_resp(s2, seen)
            return {"kind": "json"}
        if t == "array":
            inner = self.resolve_resp(sch.get("items") or {}, seen)
            if inner["kind"] in ("model", "gen"):
                return {"kind": "arr", "t": "Vec<" + inner["t"] + ">", "elem": inner}
            return {"kind": "json"}
        return {"kind": "json"}

    def emit_union_enum(self, name, variants):
        out = []
        out.append("#[derive(Drop)]")
        out.append("pub enum " + name + " {")
        for vname, d in variants:
            out.append("    " + vname + "(" + d["t"] + "),")
        out.append("}")
        out.append("impl " + name + " {")
        out.append("    pub fn to_json(&self) -> String {")
        out.append("        match self {")
        for vname, d in variants:
            out.append("            " + name + "::" + vname + "(v) => {")
            if d["k"] == "ref":
                out.append("                v.to_json()")
            else:
                out.append("                let mut out = String::new();")
                for line in self.emit_value(d, "out", "v", "                "):
                    out.append("                " + line)
                out.append("                out")
            out.append("            }")
        out.append("        }")
        out.append("    }")
        out.append("    pub fn from_json(root: &JsonValue) -> Result<" + name + ", ModelError> {")
        for vname, d in variants:
            k = d["k"]
            if k == "ref":
                out.append("        match " + d["t"] + "::from_json(root) {")
                out.append("            Ok(v) => { return Ok(" + name + "::" + vname + "(v)); }")
                out.append("            Err(_) => {}")
                out.append("        }")
            elif k == "str":
                out.append("        match root {")
                out.append("            JsonValue::String(s) => { return Ok(" + name + "::" + vname + "(String::from(s.as_str()))); }")
                out.append("            _ => {}")
                out.append("        }")
            elif k == "num":
                out.append("        match root {")
                out.append("            JsonValue::Number(n) => { return Ok(" + name + "::" + vname + "(String::from(n.as_str()))); }")
                out.append("            _ => {}")
                out.append("        }")
            elif k == "bool":
                out.append("        match root {")
                out.append("            JsonValue::Bool(b) => { return Ok(" + name + "::" + vname + "(*b)); }")
                out.append("            _ => {}")
                out.append("        }")
            else:
                helper = {"i64": "d_i64", "snow": "d_snow"}[k]
                out.append("        match " + helper + "(root, \"" + name + "\") {")
                out.append("            Ok(v) => { return Ok(" + name + "::" + vname + "(v)); }")
                out.append("            Err(_) => {}")
                out.append("        }")
        out.append("        Err(ModelError::WrongType(String::from(\"" + name + "\")))")
        out.append("    }")
        reserved = set(["to_json", "encode", "from_json"])
        for vname, d in variants:
            k = d["k"]
            fn = snake_name(vname)
            if fn in reserved:
                fn = fn + "_value"
            if k == "str" or k == "num":
                out.append("    pub fn " + fn + "(value: &str) -> " + name + " { " + name + "::" + vname + "(String::from(value)) }")
            else:
                out.append("    pub fn " + fn + "(value: " + d["t"] + ") -> " + name + " { " + name + "::" + vname + "(value) }")
            out.append("    pub fn is_" + snake_name(vname) + "(&self) -> bool { match self { " + name + "::" + vname + "(_) => true, _ => false } }")
            k = d["k"]
            if k in ("i64", "bool", "snow"):
                out.append("    pub fn as_" + snake_name(vname) + "(&self) -> Option<" + d["t"] + "> { match self { " + name + "::" + vname + "(v) => Some(*v), _ => None } }")
            elif k in ("str", "num"):
                out.append("    pub fn as_" + snake_name(vname) + "(&self) -> Option<&str> { match self { " + name + "::" + vname + "(v) => Some(v.as_str()), _ => None } }")
            else:
                out.append("    pub fn as_" + snake_name(vname) + "(&self) -> Option<&" + d["t"] + "> { match self { " + name + "::" + vname + "(v) => Some(v), _ => None } }")
        out.append("    pub fn encode(&self) -> String { self.to_json() }")
        out.append("}")
        out.append("")
        return out

    def emit_typed_method(self, op, qname):
        out = []
        m = op["mname"]
        sig = ["&self"]
        call_args = []
        for pname in op["path_params"]:
            rn = sanitize_field(pname)
            sig.append(rn + ": " + param_type(pname))
            call_args.append(rn)
        if qname is not None:
            sig.append("query: Option<&" + qname + ">")
            call_args.append("query_text.as_str()")
        body_desc = op.get("body_desc")
        if body_desc is not None:
            sig.append("body: " + self.body_param_type(body_desc))
            call_args.append("Some(body_text.as_str())")
        resp = op.get("resp_desc")
        if resp is None:
            resp = {"kind": "unit"}
        if resp["kind"] == "unit":
            ret = "()"
        elif resp["kind"] == "json":
            ret = "JsonValue"
        else:
            ret = resp["t"]
        out.append("    pub fn " + m + "_typed(" + ", ".join(sig) + ") -> Result<" + ret + ", ApiFailure> {")
        if qname is not None:
            out.append("        let query_text = match query {")
            out.append("            Some(value) => value.to_query(),")
            out.append("            None => String::from(\"\"),")
            out.append("        };")
        if body_desc is not None:
            out.extend(self.body_serialize(body_desc))
        call = "self." + m + "(" + ", ".join(call_args) + ")?"
        if resp["kind"] == "unit":
            out.append("        let _ = " + call + ";")
            out.append("        Ok(())")
        elif resp["kind"] == "json":
            out.append("        let value = " + call + ";")
            out.append("        Ok(value)")
        elif resp["kind"] in ("model", "gen"):
            out.append("        let value = " + call + ";")
            out.append("        match " + resp["t"] + "::from_json(&value) {")
            out.append("            Ok(v) => Ok(v),")
            out.append("            Err(e) => Err(ApiFailure::InvalidModel(e)),")
            out.append("        }")
        else:
            out.append("        let value = " + call + ";")
            out.append("        decode_vec(&value, |item| " + resp["elem"]["t"] + "::from_json(item))")
        out.append("    }")
        out.append("")
        return out

def gen_typed(base, spec):
    tg = TypedGen(base, spec)
    out = []
    out.append("//! Generated typed request models, query builders and api_*_typed helpers")
    out.append("//! from the official Discord OpenAPI specification (discord/discord-api-spec).")
    out.append("//! Do not edit by hand; regenerate with scripts/generate_rest.py.")
    out.append("")
    out.append("use super::json;")
    out.append("use crate::json::JsonValue;")
    out.append("use crate::model::ModelError;")
    out.append("use crate::{ApiFailure, DiscordRest, Snowflake};")
    out.append("use std::string::String;")
    out.append("use std::vec::Vec;")
    out.append("")
    out.append(DECODE_HELPERS)
    out.append(QUERY_HELPERS)
    struct_count = 0
    field_count = 0
    query_count = 0
    method_count = 0
    union_count = 0
    for op in tg.ops:
        op["body_desc"] = tg.resolve_body(op)
        op["resp_desc"] = tg.resolve_response(op)
    for tname, schema, key in tg.structs:
        out.extend(tg.emit_struct(tname, schema, key))
        struct_count += 1
        field_count += len(schema.get("properties") or {})
    for uname, variants in tg.unions:
        out.extend(tg.emit_union_enum(uname, variants))
        union_count += 1
    query_by_op = {}
    for op in tg.ops:
        qname, qlines = tg.emit_query_struct(op)
        if qname is not None:
            out.extend(qlines)
            query_count += 1
        query_by_op[op["mname"]] = qname
    out.append("impl DiscordRest {")
    for op in tg.ops:
        out.extend(tg.emit_typed_method(op, query_by_op.get(op["mname"])))
        method_count += 1
    out.append("}")
    return "\n".join(out), struct_count, field_count, query_count, method_count, union_count



def const_name(title, value):
    raw = title if title else str(value)
    s = re.sub(r"[^A-Za-z0-9]+", "_", raw).strip("_").upper()
    if not s:
        s = "V_" + re.sub(r"[^A-Za-z0-9]+", "_", str(value)).strip("_")
    if s[0].isdigit():
        s = "V_" + s
    return s

def gen_enums(spec):
    schemas = spec.get("components", {}).get("schemas", {})
    out = []
    out.append("//! Generated constant namespaces for OpenAPI const-union schemas")
    out.append("//! (discord/discord-api-spec). Regenerate with scripts/generate_rest.py.")
    out.append("")
    out.append("use std::string::String;")
    out.append("")
    used = set()
    count = 0
    for name, sch in schemas.items():
        if not isinstance(sch, dict):
            continue
        branches = None
        for key in ("oneOf", "anyOf"):
            if sch.get(key):
                branches = sch[key]
                break
        if not branches:
            continue
        if not all(isinstance(b, dict) and "const" in b for b in branches):
            continue
        vals = [b["const"] for b in branches]
        if all(isinstance(v, str) for v in vals):
            kind = "str"
        elif all(isinstance(v, bool) for v in vals):
            kind = "bool"
        elif all(isinstance(v, int) and not isinstance(v, bool) for v in vals):
            kind = "int"
        else:
            continue
        base = sanitize_type(name) + "Values"
        ename = base
        n = 2
        while ename in used:
            ename = base + str(n)
            n += 1
        used.add(ename)
        seen_consts = set()
        items = []
        for b in branches:
            v = b["const"]
            cname = const_name(b.get("title"), v)
            cand = cname
            k = 2
            while cand in seen_consts:
                cand = cname + "_" + str(k)
                k += 1
            seen_consts.add(cand)
            items.append((cand, v))
        out.append("pub struct " + ename + ";")
        out.append("impl " + ename + " {")
        for cname, v in items:
            if kind == "str":
                lit = '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
                out.append("    pub const " + cname + ": &str = " + lit + ";")
            elif kind == "int":
                out.append("    pub const " + cname + ": i64 = " + str(v) + ";")
            else:
                out.append("    pub const " + cname + ": bool = " + ("true" if v else "false") + ";")
        if kind == "str":
            out.append("    pub fn is_known(value: &str) -> bool {")
            out.append("        match value {")
            pats = []
            for cname, v in items:
                lit = '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
                pats.append(lit)
            out.append("            " + " | ".join(pats) + " => true,")
            out.append("            _ => false,")
            out.append("        }")
            out.append("    }")
        elif kind == "int":
            out.append("    pub fn is_known(value: i64) -> bool {")
            out.append("        match value {")
            out.append("            " + " | ".join(str(v) for _, v in items) + " => true,")
            out.append("            _ => false,")
            out.append("        }")
            out.append("    }")
        else:
            out.append("    pub fn is_known(value: bool) -> bool {")
            out.append("        match value {")
            out.append("            " + " | ".join("true" if v else "false" for _, v in items) + " => true,")
            out.append("            _ => false,")
            out.append("        }")
            out.append("    }")
        out.append("    pub fn count() -> usize { " + str(len(items)) + " }")
        out.append("}")
        out.append("")
        count += 1
    return "\n".join(out), count

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    candidates = []
    if len(sys.argv) > 1:
        candidates.append(sys.argv[1])
    candidates += [
        os.path.join(os.getcwd(), "openapi.json"),
        os.path.join(root, "openapi.json"),
        os.path.join(os.environ.get("TEMP", ""), "opencode", "openapi.json"),
        os.path.join(os.path.dirname(root), "discord-api-spec", "specs", "openapi.json"),
        "/workspaces/discord-api-spec/specs/openapi.json",
    ]
    spec_path = next((c for c in candidates if c and os.path.exists(c)), None)
    if not spec_path:
        print("openapi.json not found; pass its path as argument", file=sys.stderr)
        return 1
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)
    model_path = os.path.join(root, "src", "all", "model.rs")
    if not os.path.exists(model_path):
        model_path = os.path.join(root, "src", "all", "model.rt")
    with open(model_path, "r", encoding="utf-8-sig") as f:
        model_text = f.read()
    gen = Gen(spec, model_text)
    model_out, model_count = gen_models(gen)
    rest_out, op_count = gen_rest(spec)
    typed_out, req_structs, req_fields, query_structs, typed_methods, union_enums = gen_typed(gen, spec)
    enums_out, enum_count = gen_enums(spec)
    with open(os.path.join(root, "src", "all", "model_generated.rt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(model_out)
    with open(os.path.join(root, "src", "all", "rest_generated.rt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(rest_out)
    with open(os.path.join(root, "src", "all", "typed_generated.rt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(typed_out)
    with open(os.path.join(root, "src", "all", "enums_generated.rt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(enums_out)
    print("spec:", spec_path)
    print("operations:", op_count)
    print("models:", model_count)
    print("existing decodable reused:", len(gen.existing_decodable))
    print("typed request structs:", req_structs, "fields:", req_fields)
    print("typed query structs:", query_structs)
    print("typed helpers:", typed_methods)
    print("typed unions:", union_enums)
    print("enum namespaces:", enum_count)
    return 0

if __name__ == "__main__":
    sys.exit(main())
