from flask import Flask, request, jsonify, render_template
import requests
import base64
import json

app = Flask(__name__)

def decodificar_dados(token_jwt):
    try:
        # Decodifica o payload do JWT enviado pelas APIs
        payload_b64 = token_jwt.split('.')[1]
        missing_padding = len(payload_b64) % 4
        if missing_padding: 
            payload_b64 += '=' * (4 - missing_padding)
        dados_json = base64.b64decode(payload_b64).decode('utf-8')
        return json.loads(dados_json)
    except:
        return None

@app.route('/')
def index():
    # Renderiza o seu HTML que está na pasta /templates
    return render_template('index.html')

@app.route('/consultar', methods=['POST'])
def consultar():
    try:
        data = request.json
        cpf = "".join(filter(str.isdigit, data.get('cpf', '')))

        if len(cpf) != 11:
            return jsonify({"erro": "CPF deve ter 11 dígitos"}), 400

        # API de consulta
        url = "https://central.bingo.bet.br/api/clientes/consultar-cpf"
        headers = {
            'Origin': 'https://bingo.bet.br',
            'Referer': 'https://bingo.bet.br/',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, params={'cpf': cpf}, headers=headers, timeout=10)
        res_json = response.json()

        if res_json.get('success') and 'results' in res_json:
            token = res_json['results'].get('dados')
            dados_finais = decodificar_dados(token)
            if dados_finais:
                return jsonify(dados_finais)
        
        return jsonify({"erro": "CPF não encontrado ou API instável"}), 404

    except Exception as e:
        return jsonify({"erro": f"Erro interno: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
    