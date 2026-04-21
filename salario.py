import json
from flask import Flask, render_template, request
from decimal import Decimal, ROUND_HALF_UP
from datetime import date

app = Flask(__name__)

def carregar_config():
    with open('dados.json', 'r', encoding='utf-8') as f:
        return json.load(f)
    
def calcular_inss(base):
    valor_desc = 0
    if base <= 1412.00:
        valor_desc = 7.5
        return (base * Decimal('0.075')), valor_desc
    elif base <= 2666.68:
        valor_desc = 9
        return ((base - Decimal('1412.00')) * Decimal('0.09') + Decimal('105.90')), valor_desc
    elif base <= 4000.03:
        valor_desc = 12
        return ((base - Decimal('2666.68')) * Decimal('0.12') + Decimal('218.82')), valor_desc
    else:
        valor_desc = 14
        return ((base - Decimal('4000.03')) * Decimal('0.14') + Decimal('378.82')), valor_desc

def calcular_irrf(bruto, inss, dependentes=0):
    faixa_irrf = ""
    deducao_dependentes = Decimal(str(dependentes)) * Decimal('189.59')
    base_legal = bruto - inss - deducao_dependentes
    base_simplificada = bruto - Decimal('564.80')
    base_calculo = min(base_legal, base_simplificada) if base_legal > 0 else Decimal('0')
    if base_calculo <= 2259.20:
        imposto = Decimal('0')
    elif base_calculo <= 2826.65:
        faixa_irrf = 1
        imposto = (base_calculo * Decimal('0.075')) - Decimal('169.44')
    elif base_calculo <= 3751.05:
        faixa_irrf = 2
        imposto = (base_calculo * Decimal('0.15')) - Decimal('381.44')
    elif base_calculo <= 4664.68:
        faixa_irrf = 3
        imposto = (base_calculo * Decimal('0.225')) - Decimal('662.77')
    else:
        faixa_irrf = 4
        imposto = (base_calculo * Decimal('0.275')) - Decimal('896.00')
    imposto = max(Decimal('0'), imposto).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return imposto, base_calculo, faixa_irrf
def moeda(v):
    return "{:,.2f}".format(v).replace(",", "X").replace(".", ",").replace("X", ".")

@app.route('/', methods=['GET', 'POST'])
def home():
    config = carregar_config()
    professores = config.get('funcionarios', [])
    id_escolhido = request.args.get('id_funcionario')
    
    selecionado = None
    if id_escolhido:
        for f in professores:
            if str(f.get('nome')) == str(id_escolhido) or str(f.get('id')) == str(id_escolhido):
                selecionado = f
                break

    try:
        turmas_input = int(request.args.get('turmas', 0))
        turmas_80_input = int(request.args.get('turmas_80', 0))
        horas_extras_input = float(request.args.get('horas_extras', 0))
        vt_check = request.args.get('vt', 'n')
    except ValueError:
        return "Por favor, insira números válidos."
    
    hora_aula = Decimal('23.35')
    semanas = Decimal('4.5')
    adicional_extraclasse_percentual = Decimal('0.10')

    turmas = turmas_input * 2
    turmas_80 = turmas_80_input * 0.33 * 2
    horas_extras = Decimal(str(horas_extras_input))
    turmas += turmas_80
    horas_mes = Decimal(turmas) * semanas
    
    salario_mensal_horista = horas_mes * hora_aula
    carga_horaria_variavel = horas_extras * hora_aula
    soma_horas = salario_mensal_horista + carga_horaria_variavel
    dsr = (soma_horas / 6).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    extra_classe = ((soma_horas + dsr) * adicional_extraclasse_percentual).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    salario_bruto = soma_horas + dsr + extra_classe

    if vt_check == 's':
        vt = (salario_bruto * Decimal('0.06')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    else:
        vt = 0
    inss, valor_desc= calcular_inss(salario_bruto)
    inss = inss.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    irrf, base_irrf, faixa_irrf = calcular_irrf(salario_bruto, inss)
    fgts = (salario_bruto * Decimal('0.08')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    total_desc = vt + inss + irrf
    salario_liquido = salario_bruto - total_desc
    periodo = date.today()
    periodo = periodo.strftime("%m/%Y")
    valores = {
        "horas_mes": horas_mes, "horas_extras": horas_extras, "valor_desc": valor_desc,
        "salario_mensal_horista": salario_mensal_horista, "dsr": dsr, "extra_classe": extra_classe, "carga_horaria_variavel": carga_horaria_variavel,
        "vt": vt, "inss": inss,
        "fgts": fgts, "irrf": irrf, "total_desc": total_desc,
        "hora_aula": hora_aula, "base_irrf": base_irrf,
        "salario_bruto": salario_bruto, "salario_liquido": salario_liquido,
    }
    valores_formatados = {k: moeda(v) for k, v in valores.items()}
    
    return render_template('index.html',
                           **valores_formatados,
                           config = config,
                           periodo = periodo,
                           faixa_irrf = faixa_irrf,
                           professores = professores,
                           selecionado = selecionado,
                           )

if __name__ == '__main__':
    app.run(debug=True)