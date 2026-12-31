BEGIN {
    print "#![dialect(Rust)]"
    print "#![targets(\"x86_64-linux\")]"
    print ""
    print "use discord::*;"
    print "use std::time::Duration;"
    print "use std::vec::Vec;"
}

/^```rust$/ {
    parts += 1
    is_code = 1
    print ""
    print "pub fn part_" parts "("
    print "    bot: &Bot,"
    print "    message: &Message,"
    print "    interaction: &Interaction,"
    print "    (application_id, guild_id, channel_id): (Snowflake, Snowflake, Snowflake),"
    print "    (user_id, role_id, message_id): (Snowflake, Snowflake, Snowflake),"
    print "    (token, client_secret, code, verifier): (&str, &str, &str, &str),"
    print "    (public_key, signature, timestamp, body): (&str, &str, &str, &[u8]),"
    print "    packets: Vec<Vec<u8>>,"
    print ") -> Result<(), Error> {"
    next
}

/^```$/ && is_code {
    is_code = 0
    print "    Ok(())"
    print "}"
    next
}

is_code { print "    " $0 }
