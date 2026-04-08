import socket
import re

ip = "127.0.0.1"
port = 80

#Envia uma requisição HTTP GET para o host e retorna a resposta completa.
def send_request(host, path="/"):
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((host, port))
        request = "GET {} HTTP/1.1\r\nHost: {}\r\nConnection: close\r\n\r\n".format(path, host)
        client_socket.sendall(request.encode())
        response = client_socket.recv(4096).decode()
        return response
    finally:
        client_socket.close()

#Lida com a resposta do servidor e segue redirecionamentos ou reenvia requisições em caso de erro.
def handle_response(host, path="/", retries=3):
    while retries > 0:
        response = send_request(host, path)
        first_line = response.split("\r\n")[0]
        print("-----------------")
        print(first_line)
        print("-----------------")

        if "200 OK" in first_line:
            print("✅ Sucesso! Exibindo a página:")
            print(response)
            return response
        elif "301" in first_line or "302" in first_line:
            print("🔀 Redirecionamento detectado.")
            match = re.search(r"Location: (.+?)\r\n", response, re.IGNORECASE)
            if match:
                new_url = match.group(1).strip()
                print(f"➡️ Seguindo redirecionamento para: {new_url}")

                # Extrair host e caminho do novo URL
                if new_url.startswith("http"):
                    new_host = new_url.split("/")[2]  # Pega o domínio
                    new_path = "/" + "/".join(new_url.split("/")[3:])  # Pega o caminho
                else:
                    new_host = host  # Mesmo host
                    new_path = new_url  # Apenas o novo caminho

                #Solução recursiva, irá voltar a entrar na mesma função, mas desta vez irá dar outro código
                return handle_response(new_host, new_path, retries)
            else:
                print("⚠️ Redirecionamento sem cabeçalho 'Location'.")
        elif "400" in first_line or "500" in first_line:
            print("⚠️ Erro detectado, tentando novamente...")
            retries -= 1
        else:
            print("ℹ️ Resposta inesperada:")
            print(response)
            return response

    print("❌ Falha após múltiplas tentativas.")
    return None

handle_response(ip)