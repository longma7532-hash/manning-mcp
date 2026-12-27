//! Protocolo MCP: initialize, tools/list, tools/call y ping.
//! El cálculo lo hace el crate verificado `hidraulica`, y los números los lee y los
//! escribe el crate verificado `json_rt`.

use crate::json::{self, Json};

/// Versión preferida: se responde con ella si el cliente pide una que no conocemos.
const VERSION_PROTOCOLO: &str = "2025-06-18";

/// Versiones de MCP cuyo subconjunto (initialize, tools/list, tools/call, ping)
/// implementa este servidor sin cambios. Falta `2025-03-26` a propósito: esa versión
/// obliga a recibir lotes JSON-RPC y aquí se rechazan.
fn version_soportada(version: &str) -> bool {
    match version {
        "2025-06-18" | "2024-11-05" => true,
        _ => false,
    }
}

/// Atiende un mensaje. Las notificaciones (sin `id`) no llevan respuesta.
pub fn atender(mensaje: &str) -> Option<String> {
    let pedido = match json::analizar(mensaje) {
        Some(p) => p,
        None => return Some(error("null", -32700, "JSON inválido")),
    };
    // JSON-RPC 2.0: un pedido es un objeto. MCP (2025-06-18) no admite lotes.
    match &pedido {
        Json::Objeto(_) => {}
        _ => return Some(error("null", -32600, "Solicitud inválida")),
    }
    // MCP exige que el `id` sea texto o número (nunca null); si no, no se puede
    // devolver tal cual y se responde con id null.
    let id = match pedido.campo("id") {
        Some(id) => match id {
            Json::Numero(_) | Json::Texto(_) => id.escribir(),
            _ => return Some(error("null", -32600, "Solicitud inválida")),
        },
        None => return None, // notificación, p. ej. notifications/initialized
    };
    match pedido.campo("jsonrpc").and_then(|v| v.texto()) {
        Some("2.0") => {}
        _ => return Some(error(&id, -32600, "Solicitud inválida")),
    }
    let metodo = match pedido.campo("method").and_then(|m| m.texto()) {
        Some(m) => m,
        None => return Some(error(&id, -32600, "Falta el método")),
    };
    let params = pedido.campo("params");

    match metodo {
        "initialize" => Some(exito(&id, &inicializar(params))),
        "ping" => Some(exito(&id, "{}")),
        "tools/list" => Some(exito(&id, &lista_herramientas())),
        "tools/call" => Some(match llamar_herramienta(params) {
            Ok(r) => exito(&id, &r),
            Err(mensaje) => error(&id, -32602, mensaje),
        }),
        _ => Some(error(&id, -32601, "Método no soportado")),
    }
}

fn inicializar(params: Option<&Json>) -> String {
    // Negociación de MCP: si el cliente pide una versión que soportamos, se
    // responde con esa; si no (o no la manda), con la nuestra, y el cliente decide.
    let pedida = params
        .and_then(|p| p.campo("protocolVersion"))
        .and_then(|v| v.texto())
        .unwrap_or(VERSION_PROTOCOLO);
    let version = if version_soportada(pedida) { pedida } else { VERSION_PROTOCOLO };
    let mut s = String::from("{\"protocolVersion\":");
    s.push_str(&json::entre_comillas(version));
    s.push_str(",\"capabilities\":{\"tools\":{}},");
    s.push_str("\"serverInfo\":{\"name\":\"manning-mcp\",\"version\":\"0.1.0\"},");
    s.push_str("\"instructions\":\"Calculos hidraulicos de Manning con un nucleo verificado en Rattle. Unidades SI: metros, m/m, m3/s.\"}");
    s
}

fn lista_herramientas() -> String {
    String::from(concat!(
        "{\"tools\":[",
        "{\"name\":\"caudal_canal_rectangular\",",
        "\"description\":\"Caudal de un canal rectangular por la ecuacion de Manning. Nucleo con contratos probados en Rattle.\",",
        "\"inputSchema\":{\"type\":\"object\",\"properties\":{",
        "\"base_m\":{\"type\":\"number\",\"description\":\"Ancho de solera en metros (0.001 a 20)\"},",
        "\"tirante_m\":{\"type\":\"number\",\"description\":\"Tirante en metros (0 a 10)\"},",
        "\"pendiente\":{\"type\":\"number\",\"description\":\"Pendiente longitudinal en m/m (0.000001 a 0.2)\"},",
        "\"n_manning\":{\"type\":\"number\",\"description\":\"Coeficiente de rugosidad n (0.005 a 0.05)\"}",
        "},\"required\":[\"base_m\",\"tirante_m\",\"pendiente\",\"n_manning\"]}},",
        "{\"name\":\"tirante_normal_rectangular\",",
        "\"description\":\"Tirante normal de un canal rectangular para un caudal dado (biseccion probada en Rattle).\",",
        "\"inputSchema\":{\"type\":\"object\",\"properties\":{",
        "\"base_m\":{\"type\":\"number\",\"description\":\"Ancho de solera en metros (0.001 a 20)\"},",
        "\"pendiente\":{\"type\":\"number\",\"description\":\"Pendiente longitudinal en m/m (0.000001 a 0.2)\"},",
        "\"n_manning\":{\"type\":\"number\",\"description\":\"Coeficiente de rugosidad n (0.005 a 0.05)\"},",
        "\"caudal_m3s\":{\"type\":\"number\",\"description\":\"Caudal de diseno en m3/s (desde 0.001)\"}",
        "},\"required\":[\"base_m\",\"pendiente\",\"n_manning\",\"caudal_m3s\"]}},",
        "{\"name\":\"caudal_canal_trapezoidal\",",
        "\"description\":\"Caudal y numero de Froude de un canal trapezoidal por la ecuacion de Manning. Nucleo con contratos probados en Rattle.\",",
        "\"inputSchema\":{\"type\":\"object\",\"properties\":{",
        "\"base_m\":{\"type\":\"number\",\"description\":\"Ancho de solera en metros (0.001 a 20)\"},",
        "\"talud_z\":{\"type\":\"number\",\"description\":\"Talud z horizontal por 1 vertical (0 a 10; 0 es rectangular)\"},",
        "\"tirante_m\":{\"type\":\"number\",\"description\":\"Tirante en metros (0 a 10)\"},",
        "\"pendiente\":{\"type\":\"number\",\"description\":\"Pendiente longitudinal en m/m (0.000001 a 0.2)\"},",
        "\"n_manning\":{\"type\":\"number\",\"description\":\"Coeficiente de rugosidad n (0.005 a 0.05)\"}",
        "},\"required\":[\"base_m\",\"talud_z\",\"tirante_m\",\"pendiente\",\"n_manning\"]}},",
        "{\"name\":\"tirante_normal_trapezoidal\",",
        "\"description\":\"Tirante normal de un canal trapezoidal para un caudal dado, con su numero de Froude (biseccion probada en Rattle).\",",
        "\"inputSchema\":{\"type\":\"object\",\"properties\":{",
        "\"base_m\":{\"type\":\"number\",\"description\":\"Ancho de solera en metros (0.001 a 20)\"},",
        "\"talud_z\":{\"type\":\"number\",\"description\":\"Talud z horizontal por 1 vertical (0 a 10; 0 es rectangular)\"},",
        "\"pendiente\":{\"type\":\"number\",\"description\":\"Pendiente longitudinal en m/m (0.000001 a 0.2)\"},",
        "\"n_manning\":{\"type\":\"number\",\"description\":\"Coeficiente de rugosidad n (0.005 a 0.05)\"},",
        "\"caudal_m3s\":{\"type\":\"number\",\"description\":\"Caudal de diseno en m3/s (desde 0.000001)\"}",
        "},\"required\":[\"base_m\",\"talud_z\",\"pendiente\",\"n_manning\",\"caudal_m3s\"]}},",
        "{\"name\":\"caudal_conducto_circular\",",
        "\"description\":\"Caudal y numero de Froude de un conducto circular parcialmente lleno por la ecuacion de Manning. Nucleo con contratos probados en Rattle.\",",
        "\"inputSchema\":{\"type\":\"object\",\"properties\":{",
        "\"diametro_m\":{\"type\":\"number\",\"description\":\"Diametro interior en metros (0.1 a 10)\"},",
        "\"tirante_m\":{\"type\":\"number\",\"description\":\"Tirante en metros (0 al diametro)\"},",
        "\"pendiente\":{\"type\":\"number\",\"description\":\"Pendiente longitudinal en m/m (0.000001 a 0.2)\"},",
        "\"n_manning\":{\"type\":\"number\",\"description\":\"Coeficiente de rugosidad n (0.005 a 0.05)\"}",
        "},\"required\":[\"diametro_m\",\"tirante_m\",\"pendiente\",\"n_manning\"]}},",
        "{\"name\":\"tirante_normal_circular\",",
        "\"description\":\"Tirante normal de un conducto circular para un caudal dado, con su numero de Froude (biseccion probada en Rattle, hasta el 93 % del diametro).\",",
        "\"inputSchema\":{\"type\":\"object\",\"properties\":{",
        "\"diametro_m\":{\"type\":\"number\",\"description\":\"Diametro interior en metros (0.1 a 10)\"},",
        "\"pendiente\":{\"type\":\"number\",\"description\":\"Pendiente longitudinal en m/m (0.000001 a 0.2)\"},",
        "\"n_manning\":{\"type\":\"number\",\"description\":\"Coeficiente de rugosidad n (0.005 a 0.05)\"},",
        "\"caudal_m3s\":{\"type\":\"number\",\"description\":\"Caudal de diseno en m3/s (desde 0.000001)\"}",
        "},\"required\":[\"diametro_m\",\"pendiente\",\"n_manning\",\"caudal_m3s\"]}}",
        "]}"
    ))
}

/// MCP 2025-06-18 (server/tools, Error Handling): una herramienta desconocida es un
/// error de protocolo (-32602). Los datos malos de una herramienta que sí existe son
/// un error de ejecución y van en el resultado con `isError: true`.
fn llamar_herramienta(params: Option<&Json>) -> Result<String, &'static str> {
    let nombre = match params.and_then(|p| p.campo("name")).and_then(|n| n.texto()) {
        Some(n) => n,
        None => return Err("Falta el nombre de la herramienta"),
    };
    let args = params.and_then(|p| p.campo("arguments"));
    match nombre {
        "caudal_canal_rectangular" => Ok(caudal(args)),
        "tirante_normal_rectangular" => Ok(tirante(args)),
        "caudal_canal_trapezoidal" => Ok(caudal_trapecio(args)),
        "tirante_normal_trapezoidal" => Ok(tirante_trapecio(args)),
        "caudal_conducto_circular" => Ok(caudal_circulo(args)),
        "tirante_normal_circular" => Ok(tirante_circulo(args)),
        _ => Err("Herramienta desconocida"),
    }
}

/// Lee un argumento numérico y lo pasa a entero con `decimales` cifras.
fn argumento(args: Option<&Json>, clave: &str, decimales: u32) -> Option<u64> {
    let texto = args?.campo(clave)?.numero()?;
    json_rt::escalar(texto.trim().as_bytes(), decimales)
}

fn caudal(args: Option<&Json>) -> String {
    let base = argumento(args, "base_m", 3);
    let tirante = argumento(args, "tirante_m", 3);
    let pendiente = argumento(args, "pendiente", 6);
    let n = argumento(args, "n_manning", 4);
    let (base, tirante, pendiente, n) = match (base, tirante, pendiente, n) {
        (Some(b), Some(y), Some(s), Some(n)) => (b, y, s, n),
        _ => return resultado(true, "Faltan datos o no son numeros positivos (sin exponentes)."),
    };
    match hidraulica::calcular_caudal(base, tirante, pendiente, n) {
        Some(q_ls) => {
            let mut t = String::from("Caudal Q = ");
            t.push_str(&json_rt::decimal(q_ls, 3));
            t.push_str(" m3/s (");
            t.push_str(&q_ls.to_string());
            t.push_str(" L/s, truncado). Datos usados: b = ");
            t.push_str(&json_rt::decimal(base, 3));
            t.push_str(" m, y = ");
            t.push_str(&json_rt::decimal(tirante, 3));
            t.push_str(" m, S = ");
            t.push_str(&json_rt::decimal(pendiente, 6));
            t.push_str(", n = ");
            t.push_str(&json_rt::decimal(n, 4));
            t.push('.');
            resultado(false, &t)
        }
        None => resultado(true, "Datos fuera de rango: b 0.001-20 m, y 0-10 m, S 0.000001-0.2, n 0.005-0.05."),
    }
}

fn tirante(args: Option<&Json>) -> String {
    let base = argumento(args, "base_m", 3);
    let pendiente = argumento(args, "pendiente", 6);
    let n = argumento(args, "n_manning", 4);
    let q = argumento(args, "caudal_m3s", 3); // en L/s
    let (base, pendiente, n, q) = match (base, pendiente, n, q) {
        (Some(b), Some(s), Some(n), Some(q)) => (b, s, n, q),
        _ => return resultado(true, "Faltan datos o no son numeros positivos (sin exponentes)."),
    };
    match hidraulica::calcular_tirante(base, pendiente, n, q) {
        Some(y_mm) => {
            let mut t = String::from("Tirante normal yn = ");
            t.push_str(&json_rt::decimal(y_mm, 3));
            t.push_str(" m (el menor tirante, al milimetro, cuyo caudal llega a ");
            t.push_str(&json_rt::decimal(q, 3));
            t.push_str(" m3/s).");
            resultado(false, &t)
        }
        None => resultado(
            true,
            "Sin solucion: datos fuera de rango o el caudal no se alcanza ni con 10 m de tirante.",
        ),
    }
}

/// Froude con 3 decimales y el régimen: entre 0.980 y 1.020 se dice "cercano al critico".
fn texto_froude(f: Option<u64>) -> String {
    match f {
        Some(f) => {
            let mut t = String::from("Froude F = ");
            t.push_str(&json_rt::decimal(f, 3));
            t.push_str(if f < 980 {
                " (subcritico)"
            } else if f <= 1020 {
                " (cercano al critico)"
            } else {
                " (supercritico)"
            });
            t
        }
        None => String::from("Sin Froude (tirante 0)"),
    }
}

fn caudal_trapecio(args: Option<&Json>) -> String {
    let base = argumento(args, "base_m", 3);
    let talud = argumento(args, "talud_z", 3);
    let tirante = argumento(args, "tirante_m", 3);
    let pendiente = argumento(args, "pendiente", 6);
    let n = argumento(args, "n_manning", 4);
    let (base, talud, tirante, pendiente, n) = match (base, talud, tirante, pendiente, n) {
        (Some(b), Some(z), Some(y), Some(s), Some(n)) => (b, z, y, s, n),
        _ => return resultado(true, "Faltan datos o no son numeros positivos (sin exponentes)."),
    };
    match hidraulica::calcular_caudal_trapecio(base, talud, tirante, pendiente, n) {
        Some(q_mls) => {
            let mut t = String::from("Caudal Q = ");
            t.push_str(&json_rt::decimal(q_mls, 6));
            t.push_str(" m3/s (truncado al mL/s). ");
            t.push_str(&texto_froude(hidraulica::calcular_froude_trapecio(base, talud, tirante, pendiente, n)));
            t.push_str(". Datos usados: b = ");
            t.push_str(&json_rt::decimal(base, 3));
            t.push_str(" m, z = ");
            t.push_str(&json_rt::decimal(talud, 3));
            t.push_str(", y = ");
            t.push_str(&json_rt::decimal(tirante, 3));
            t.push_str(" m, S = ");
            t.push_str(&json_rt::decimal(pendiente, 6));
            t.push_str(", n = ");
            t.push_str(&json_rt::decimal(n, 4));
            t.push('.');
            resultado(false, &t)
        }
        None => resultado(
            true,
            "Datos fuera de rango: b 0.001-20 m, z 0-10, y 0-10 m, S 0.000001-0.2, n 0.005-0.05.",
        ),
    }
}

fn tirante_trapecio(args: Option<&Json>) -> String {
    let base = argumento(args, "base_m", 3);
    let talud = argumento(args, "talud_z", 3);
    let pendiente = argumento(args, "pendiente", 6);
    let n = argumento(args, "n_manning", 4);
    let q = argumento(args, "caudal_m3s", 6); // en mL/s
    let (base, talud, pendiente, n, q) = match (base, talud, pendiente, n, q) {
        (Some(b), Some(z), Some(s), Some(n), Some(q)) => (b, z, s, n, q),
        _ => return resultado(true, "Faltan datos o no son numeros positivos (sin exponentes)."),
    };
    match hidraulica::calcular_tirante_trapecio(base, talud, pendiente, n, q) {
        Some(y_mm) => {
            let mut t = String::from("Tirante normal yn = ");
            t.push_str(&json_rt::decimal(y_mm, 3));
            t.push_str(" m (el menor tirante, al milimetro, cuyo caudal llega a ");
            t.push_str(&json_rt::decimal(q, 6));
            t.push_str(" m3/s). ");
            t.push_str(&texto_froude(hidraulica::calcular_froude_trapecio(base, talud, y_mm, pendiente, n)));
            t.push('.');
            resultado(false, &t)
        }
        None => resultado(
            true,
            "Sin solucion: datos fuera de rango o el caudal no se alcanza ni con 10 m de tirante.",
        ),
    }
}

/// Froude del tubo y cuánto se llena: con el tubo lleno no hay espejo de agua ni Froude.
fn texto_tubo(diametro: u64, tirante: u64, pendiente: u64, n: u64) -> String {
    let mut t = if tirante >= diametro {
        String::from("Sin Froude (tubo lleno)")
    } else {
        texto_froude(hidraulica::calcular_froude_circulo(diametro, tirante, pendiente, n))
    };
    t.push_str(". y/D = ");
    t.push_str(&json_rt::decimal(tirante * 1000 / diametro, 1));
    t.push_str(" %.");
    t
}

fn caudal_circulo(args: Option<&Json>) -> String {
    let diametro = argumento(args, "diametro_m", 3);
    let tirante = argumento(args, "tirante_m", 3);
    let pendiente = argumento(args, "pendiente", 6);
    let n = argumento(args, "n_manning", 4);
    let (diametro, tirante, pendiente, n) = match (diametro, tirante, pendiente, n) {
        (Some(d), Some(y), Some(s), Some(n)) => (d, y, s, n),
        _ => return resultado(true, "Faltan datos o no son numeros positivos (sin exponentes)."),
    };
    match hidraulica::calcular_caudal_circulo(diametro, tirante, pendiente, n) {
        Some(q_mls) => {
            let mut t = String::from("Caudal Q = ");
            t.push_str(&json_rt::decimal(q_mls, 6));
            t.push_str(" m3/s (truncado al mL/s). ");
            t.push_str(&texto_tubo(diametro, tirante, pendiente, n));
            t.push_str(" Datos usados: D = ");
            t.push_str(&json_rt::decimal(diametro, 3));
            t.push_str(" m, y = ");
            t.push_str(&json_rt::decimal(tirante, 3));
            t.push_str(" m, S = ");
            t.push_str(&json_rt::decimal(pendiente, 6));
            t.push_str(", n = ");
            t.push_str(&json_rt::decimal(n, 4));
            t.push('.');
            resultado(false, &t)
        }
        None => resultado(
            true,
            "Datos fuera de rango: D 0.1-10 m, y de 0 al diametro, S 0.000001-0.2, n 0.005-0.05.",
        ),
    }
}

fn tirante_circulo(args: Option<&Json>) -> String {
    let diametro = argumento(args, "diametro_m", 3);
    let pendiente = argumento(args, "pendiente", 6);
    let n = argumento(args, "n_manning", 4);
    let q = argumento(args, "caudal_m3s", 6); // en mL/s
    let (diametro, pendiente, n, q) = match (diametro, pendiente, n, q) {
        (Some(d), Some(s), Some(n), Some(q)) => (d, s, n, q),
        _ => return resultado(true, "Faltan datos o no son numeros positivos (sin exponentes)."),
    };
    match hidraulica::calcular_tirante_circulo(diametro, pendiente, n, q) {
        Some(y_mm) => {
            let mut t = String::from("Tirante normal yn = ");
            t.push_str(&json_rt::decimal(y_mm, 3));
            t.push_str(" m (su caudal llega a ");
            t.push_str(&json_rt::decimal(q, 6));
            t.push_str(" m3/s; con 1 mm menos, no). ");
            t.push_str(&texto_tubo(diametro, y_mm, pendiente, n));
            resultado(false, &t)
        }
        None => resultado(
            true,
            "Sin solucion: datos fuera de rango o el caudal no se alcanza con lamina libre hasta el 93 % del diametro.",
        ),
    }
}

fn resultado(es_error: bool, texto: &str) -> String {
    let mut s = String::from("{\"content\":[{\"type\":\"text\",\"text\":");
    s.push_str(&json::entre_comillas(texto));
    s.push_str("}],\"isError\":");
    s.push_str(if es_error { "true" } else { "false" });
    s.push('}');
    s
}

fn exito(id: &str, resultado: &str) -> String {
    let mut s = String::from("{\"jsonrpc\":\"2.0\",\"id\":");
    s.push_str(id);
    s.push_str(",\"result\":");
    s.push_str(resultado);
    s.push('}');
    s
}

fn error(id: &str, codigo: i32, mensaje: &str) -> String {
    let mut s = String::from("{\"jsonrpc\":\"2.0\",\"id\":");
    s.push_str(id);
    s.push_str(",\"error\":{\"code\":");
    s.push_str(&codigo.to_string());
    s.push_str(",\"message\":");
    s.push_str(&json::entre_comillas(mensaje));
    s.push_str("}}");
    s
}
