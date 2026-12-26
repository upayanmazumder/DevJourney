use std::io::{Read, Write};
use std::net::TcpListener;

struct Request {
    method: String,
    path: String,
    body: String,
}

fn parse_request

fn main() {
    let listener = TcpListener::bind("127.0.0.1:7878").unwrap();

    println!("Listening on :7878");

    for stream in listener.incoming() {
        let mut stream = stream.unwrap();

        let mut buffer = [0; 1024];
        stream.read(&mut buffer).unwrap();

        println!("{}", String::from_utf8_lossy(&buffer));

        let body = r#"{"users":[]}"#;

        let response = format! {
          "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{}",
          body.len(),
          body
        };

        stream.write_all(response.as_bytes()).unwrap();
    }
}
