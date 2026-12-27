#!/usr/bin/env python3
"""Generate the REST/OpenAPI layer of discord.rt from the official Discord spec.

Reads discord/discord-api-spec specs/openapi.json and emits:
  - src/all/rest_generated.rs: one api_* method per OpenAPI operation
    (path params typed, optional query string, optional JSON body,
     decoded JsonValue or empty response).
  - src/all/model_generated.rs: from_json decoders for object schemas that
    are not already hand-written (and decodable) in src/all/model.rs.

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
        return ("JsonValue", ("json", None))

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
                return ("JsonValue", ("json", None))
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
        if kind == "arr" or kind == "map":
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
                out.append("    pub fn from_json(value: &JsonValue) -> Result<" + gn + ", ModelError> {")
                out.append("        let entries = d_map(value, \"entries\")?;")
                out.append("        Ok(" + gn + " { entries })")
                out.append("    }")
                out.append("    pub fn entries(&self) -> &[(String, JsonValue)] { self.entries.as_slice() }")
                out.append("}")
            else:
                out.append("pub struct " + gn + " {")
                out.append("    raw: JsonValue,")
                out.append("}")
                out.append("impl " + gn + " {")
                out.append("    pub fn from_json(value: &JsonValue) -> Result<" + gn + ", ModelError> {")
                out.append("        let raw = value.clone();")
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
        out.append("    pub fn from_json(value: &JsonValue) -> Result<" + gn + ", ModelError> {")
        for prop, fname, rust_type, dec, optional in fields:
            lit = '"' + prop.replace("\\", "\\\\").replace('"', "\\\"") + '"'
            expr = gen.decode_expr(dec, "v", lit)
            fn_name = "opt_decode" if optional else "req_decode"
            out.append("        let " + fname + " = " + fn_name + "(value, " + lit + ", |v| " + expr + ")?;")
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
    with open(os.path.join(root, "src", "all", "model_generated.rt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(model_out)
    with open(os.path.join(root, "src", "all", "rest_generated.rt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(rest_out)
    print("spec:", spec_path)
    print("operations:", op_count)
    print("models:", model_count)
    print("existing decodable reused:", len(gen.existing_decodable))
    return 0

if __name__ == "__main__":
    sys.exit(main())
