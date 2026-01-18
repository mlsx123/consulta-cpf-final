from flask import Flask, request, jsonify, render_template
import requests
import base64
import json

app = Flask(__name__)

def decodificar_dados(token_jwt):
    try:
        # O token da BingoBet é um JWT. Pegamos a parte do meio (payload).
        payload_b64 = token_jwt.split('.')[1]
        # Corrige o preenchimento (padding) do base64 se necessário
        missing_padding = len(payload_b64) % 4
        if missing_padding: 
            payload_b64 += '=' * (4 - missing_padding)
        
        dados_json = base64.b64decode(payload_b64).decode('utf-8')
        return json.loads(dados_json)
    except Exception:
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/consultar', methods=['POST'])
def consultar():
    try:
        data = request.json
        cpf = "".join(filter(str.isdigit, data.get('cpf', '')))

        if len(cpf) != 11:
            return jsonify({"erro": "CPF inválido. Digite 11 números."}), 400

        url = "https://central.bingo.bet.br/api/clientes/consultar-cpf"
        
        # Headers "Camuflados" - Faz o servidor pensar que você está no Chrome
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
            'Origin': 'https://bingo.bet.br',
            'Referer': 'https://bingo.bet.br/',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-site'
        }
        
        # Realiza a requisição
        response = requests.get(url, params={'cpf': cpf}, headers=headers, timeout=15)
        
        # Se a resposta vier vazia, o IP da hospedagem foi bloqueado
        if not response.text:
            return jsonify({"erro": "O servidor de destino bloqueou a conexão desta hospedagem (IP bloqueado)."}), 403

        res_json = response.json()

        if res_json.get('success') and 'results' in res_json:
            token = res_json['results'].get('dados')
            if token:
                dados_finais = decodificar_dados(token)
                if dados_finais:
                    return jsonify(dados_finais)
        
        return jsonify({"erro": "CPF não encontrado na base de dados."}), 404

    except requests.exceptions.JSONDecodeError:
        return jsonify({"erro": "A API retornou um erro inesperado (provável bloqueio de Firewall)."}), 502
    except Exception as e:
        return jsonify({"erro": f"Erro interno: {str(e)}"}), 500

if __name__ == '__main__':
    # Mantendo a porta 8000 que é o padrão do Koyeb
    app.run(host='0.0.0.0', port=8000)
    
