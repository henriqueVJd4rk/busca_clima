from dotenv import load_dotenv
from flask import Flask, request, render_template, jsonify

from weather_service import buscar_clima_por_cidade
from database import init_db, salvar_busca, buscar_historico, cidades_mais_buscadas, total_buscas

load_dotenv()

app = Flask(__name__)

with app.app_context():
    init_db()

@app.route('/', methods=['GET'])
def home():
    cidade = request.args.get('cidade', '').strip()
    weather = None
    error = None

    if cidade:
        result = buscar_clima_por_cidade(cidade)
        if result['error']:
            error = result['message']
        else:
            weather = result['data']
            salvar_busca(cidade, weather)

    historico = buscar_historico(8)
    populares = cidades_mais_buscadas(5)
    total = total_buscas()

    return render_template(
        'index.html',
        weather=weather,
        error=error,
        cidade=cidade,
        historico=historico,
        populares=populares,
        total_buscas=total
    )

@app.route('/api/historico')
def api_historico():
    return jsonify(buscar_historico(20))

@app.route('/api/populares')
def api_populares():
    return jsonify(cidades_mais_buscadas(10))

if __name__ == '__main__':
    app.run(debug=True)
