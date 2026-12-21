//! Servidor MCP por stdio: lee un mensaje JSON-RPC por línea y responde otro.
//! Los avisos y errores internos van a stderr, nunca a stdout.

mod json;
mod mcp;

use std::io::{self, Write};

#[unconfined]
#[partial]
fn main() {
    let entrada = io::stdin();
    let mut linea = String::new();
    loop {
        linea.clear();
        match entrada.read_line(&mut linea) {
            Ok(0) => break, // el cliente cerró la conexión
            Ok(_) => {}
            Err(_) => {
                eprintln!("manning-mcp: no se pudo leer stdin");
                break;
            }
        }
        let mensaje = linea.trim();
        if mensaje.is_empty() {
            continue;
        }
        if let Some(respuesta) = mcp::atender(mensaje) {
            println!("{}", respuesta);
            let _ = io::stdout().flush();
        }
    }
}
