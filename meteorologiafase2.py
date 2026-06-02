# Projeto meteorologia PUCRS fase II - Análise de Dados Meteorológicos
# Autor: Naama Bolchat
#
# OBS IMPORTANTE:
# - Caminho relativo utilizado conforme exigido (arquivo deve estar na mesma pasta do programa)
# - Dados inválidos (ex: campos vazios) são tratados como 0.0 para evitar quebras e manter o dataset utilizável
# - Nenhuma modificação foi feita no arquivo .csv original, apenas tratamento na carga
# - Todo o processamento é feito em memória

import csv

import matplotlib.pyplot as plt

import os

caminho = os.path.dirname(os.path.abspath(__file__))

import time

# =========================================================================
# letra B: Mês mais chuvoso usando dicionário


def digitar(texto, velocidade=0.3):
    for letra in texto:
        print(letra, end='', flush=True)
        time.sleep(velocidade)
    print()


def mes_mais_chuvoso(dados):
    chuva_por_mes = {}

    for linha in dados:
        data = linha['data']
        dia, mes, ano = data.split('/')
        chave = f"{mes}/{ano}"  # exemplo: 08/2005

        if chave not in chuva_por_mes:
            chuva_por_mes[chave] = 0

        chuva_por_mes[chave] += linha['precip']

    mes_max = max(chuva_por_mes, key=chuva_por_mes.get)
    return mes_max, chuva_por_mes[mes_max]


# =====================================================================
# letra C e D: Média de tmp mínima mensal (2006–2016)
# - Retorna dicionário de medias
# - Usa mês validado
def media_temp_minima_mensal(dados):
    meses_validos = {
        "01": "janeiro", "02": "fevereiro", "03": "março",
        "04": "abril", "05": "maio", "06": "junho",
        "07": "julho", "08": "agosto", "09": "setembro",
        "10": "outubro", "11": "novembro", "12": "dezembro"
    }

    digitar('Digite o mês desejado (01 a 12):\n', velocidade=0.01)
    mes_usuario = input("").strip()
    while mes_usuario not in meses_validos:
        print("Mês inválido! Digite um mês de 01 a 12.")
        digitar("Digite o mês desejado (01 a 12):\n", velocidade=0.01)
        mes_usuario = input("").strip()

    nome_mes = meses_validos[mes_usuario]
    resultados = {}

    for ano in range(2006, 2017):
        chave = f"{nome_mes}{ano}"
        soma = 0
        cont = 0

        for linha in dados:
            dia, mes, ano_linha = linha["data"].split("/")
            if mes == mes_usuario and int(ano_linha) == ano:
                soma += linha["minima"]
                cont += 1

        resultados[chave] = (soma / cont) if cont > 0 else None

    return resultados, nome_mes, mes_usuario


# ===============================================================
# letra D: media das mínimas mensal - gráfico de 2006 a 2016
def grafico_media_minima(resultados, nome_mes):
    anos = []
    medias = []

    for chave, valor in resultados.items():
        ano = chave.replace(nome_mes, "")
        anos.append(ano)
        medias.append(valor if valor is not None else 0)

    plt.figure(figsize=(10, 6))
    plt.bar(anos, medias, color='skyblue')
    plt.title(f"Médias da Temperatura Mínima do mês de {nome_mes} (2006–2016)")
    plt.xlabel("Ano")
    plt.ylabel("Temperatura Mínima Média (°C)")
    plt.grid(axis='y')
    plt.show()


# ===============================================================
# letra E: Média geral das mínimas do período (2006–2016)


def media_geral_minimas(resultados):
    valores = [v for v in resultados.values() if v is not None]
    if not valores:
        return None
    return sum(valores) / len(valores)

# ===============================================================
# letra A : Visualização de dados por período


def visualizar_dados(dados):
    print("\nVISUALIZAÇÃO DE DADOS POR PERÍODO")
    digitar("Informe mês/ano inicial e final", velocidade=0.01)

    mes_ini = input("Mês inicial (01–12): ").strip()
    ano_ini = input("Ano inicial (1961–2016): ").strip()
    mes_fim = input("Mês final (01–12): ").strip()
    ano_fim = input("Ano final (1961–2016): ").strip()

    # validação simples (após converter para int, 1 e 01 viram o mesmo mês)
    if not (mes_ini.isdigit() and mes_fim.isdigit() and
            ano_ini.isdigit() and ano_fim.isdigit()):
        print("Entrada inválida!")
        return

    mes_ini = int(mes_ini)
    mes_fim = int(mes_fim)
    ano_ini = int(ano_ini)
    ano_fim = int(ano_fim)

    if not (1961 <= ano_ini <= 2016 and 1961 <= ano_fim <= 2016):
        print("Ano fora do intervalo 1961–2016!")
        return

    if not (1 <= mes_ini <= 12 and 1 <= mes_fim <= 12):
        print("Mês fora do intervalo 1–12!")
        return

    digitar("\nEscolha o tipo de dados:", velocidade=0.01)
    digitar("1 - Todos", velocidade=0.01)
    digitar("2 - Apenas precipitação", velocidade=0.01)
    digitar("3 - Apenas temperaturas", velocidade=0.01)
    digitar("4 - Apenas umidade e vento", velocidade=0.01)
    digitar('Opção: ', velocidade=0.01)
    opcao = input("").strip()

    print("\nRESULTADOS:\n")
    print("DATA | PRECIP | MÁX | MÍN | UMIDADE | VENTO")

    for linha in dados:
        dia, mes, ano = linha["data"].split("/")
        mes = int(mes)
        ano = int(ano)

        if (ano_ini, mes_ini) <= (ano, mes) <= (ano_fim, mes_fim):

            if opcao == "1":
                print(linha)
            elif opcao == "2":
                print(linha["data"], "| precip:", linha["precip"])
            elif opcao == "3":
                print(linha["data"], "| max:", linha["maxima"],
                      "| min:", linha["minima"])
            elif opcao == "4":
                print(linha["data"], "| umidade:", linha["um_relativa"],
                      "| vento:", linha["vel_vento"])


# ===============================================================
# # ler aquivo CSV
dados = []

with open(os.path.join(caminho, 'Anexo_Arquivo_Dados_Projeto_Logica_e_programacao_de_computadores.csv'),
          'r', encoding='utf-8') as arquivo:
    leitor = csv.DictReader(arquivo)
    for linha in leitor:
        dados.append(linha)

# =====================================================
# tratando dados, covertendo para float e realizando limpeza
for linha in dados:
    try:
        linha['precip'] = float(linha['precip'])
        linha['maxima'] = float(linha['maxima'])
        linha['minima'] = float(linha['minima'])
        linha['horas_insol'] = float(linha['horas_insol'])
        linha['temp_media'] = float(linha['temp_media'])
        linha['um_relativa'] = float(linha['um_relativa'])
        linha['vel_vento'] = float(linha['vel_vento'])
    except ValueError:
        # Dados inválidos são assumidos como 0.0
        linha['precip'] = 0.0
        linha['maxima'] = 0.0
        linha['minima'] = 0.0
        linha['horas_insol'] = 0.0
        linha['temp_media'] = 0.0
        linha['um_relativa'] = 0.0
        linha['vel_vento'] = 0.0



# ===============================================================
# ===============================================================
# ===============================================================
# invocação das funções para cada item solicitado

# ===============================================================
# =====================  LETRA A: Visualização   ===============
visualizar_dados(dados)

# ===============================================================
# =====================  LETRA B: Mês mais chuvoso  ===========
mes, total = mes_mais_chuvoso(dados)

print("\n(b) O mês mais chuvoso foi:\n")
time.sleep(1.5)
digitar(f"{mes}, com {total:.2f} mm.\n", velocidade=0.01)


# ===============================================================
# =====================   LETRAS C, D, E =======================

# (c) médias mensais
resultados, nome_mes, mes_usuario = media_temp_minima_mensal(dados)

print(f"\n(c) Médias da temperatura mínima de {nome_mes} (2006–2016):")
for k, v in resultados.items():
    print(f"{k}: {v:.2f}°C" if v is not None else f"{k}: sem dados")

# (d) gráfico
grafico_media_minima(resultados, nome_mes)

# (e) média geral
media_geral = media_geral_minimas(resultados)
print(f"\n(e) Média geral da temp. mínima de {nome_mes} (2006–2016) foi:\n")
digitar( f"{media_geral:.2f}°C\n")
