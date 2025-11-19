# === TRABALHO PRÁTICO – MANCHAS SOLARES ===
# Disciplina: Programação de Computadores

# ---------------------------------------------------
# 1- BIBLIOTECAS UTILIZADAS 
# ---------------------------------------------------
import math #Cálculos estatísticos
import os #Verificação de existência de arquivos
import datetime as dt #Manipulação de datas

import matplotlib.pyplot as plt  #Criar gráficos, plotar curvas e configurar visual.
import matplotlib.dates as mdates  #Formatar datas no eixo X e controlar ticks.
import pandas as pd  #Estruturar dados/ calcular média móvel de 13 meses/ análises complexas.

# ---------------------------------------------------
# 2- FUNÇÃO PARA LER DADOS DIÁRIOS
# ---------------------------------------------------
def ler_dados_diarios(arquivo):
    dados = {}
    resultado = dados
    try:
        with open(arquivo, 'r') as f:
            for linha in f:
                if linha.startswith('#') or not linha.strip():
                    continue
                partes = linha.split()
                try:
                    ano, mes, dia, valor = int(partes[0]), int(partes[1]), int(partes[2]), float(partes[4])
                except Exception:
                    continue
                if ano not in dados:
                    dados[ano] = {}
                if mes not in dados[ano]:
                    dados[ano][mes] = []
                dados[ano][mes].append(valor)
    except FileNotFoundError:
        print(f"Erro: Arquivo {arquivo} não encontrado.")
        resultado = {}
    except Exception as e:
        print(f"Erro ao processar o arquivo diário: {e}")
        resultado = {}
    return resultado

# ---------------------------------------------------
# 3- FUNÇÃO PARA LER DADOS MENSAIS
# ---------------------------------------------------
def ler_dados_mensais(arquivo):
    dados = {}
    resultado = dados
    try:
        with open(arquivo, 'r') as f:
            for linha in f:
                if linha.startswith('#') or not linha.strip():
                    continue
                partes = linha.split()
                try:
                    ano, mes, media = int(partes[0]), int(partes[1]), float(partes[3])
                except Exception:
                    continue
                if ano not in dados:
                    dados[ano] = {}
                dados[ano][mes] = media
    except FileNotFoundError:
        print(f"Erro: Arquivo {arquivo} não encontrado.")
        resultado = {}
    except Exception as e:
        print(f"Erro ao processar o arquivo mensal: {e}")
        resultado = {}

    return resultado

# ---------------------------------------------------
# 4- FUNÇÕES DE ANÁLISE
# ---------------------------------------------------

def dias_sem_manchas(dados, ano, mes):
    # Conta dias com zero manchas solares em um mês específico
    total = 0
    if ano in dados and mes in dados[ano]:
        total = sum(1 for v in dados[ano][mes] if v == 0)
    return total



def mais_dias_sem_manchas(dados, ano_inicio, ano_fim):
    # Encontra o mês com mais dias sem manchas solares no intervalo especificado
    ano_max = mes_max = None
    maior_qtd = -1

    for ano in range(ano_inicio, ano_fim + 1):
        # Verifica se o ano existe nos dados
        if ano in dados:
            for mes in dados[ano]:
                qtd = dias_sem_manchas(dados, ano, mes)
                # Atualiza se encontrar um mês com mais dias sem manchas
                if qtd > maior_qtd:
                    maior_qtd = qtd
                    ano_max, mes_max = ano, mes

    if maior_qtd < 0:
        # Nenhum dado encontrado
        ano_max = mes_max = None
        maior_qtd = 0

    return ano_max, mes_max, maior_qtd




def media_mensal(dados, ano, mes):
    # Calcula a média mensal de manchas solares para um mês específico
    media = 0
    if ano in dados and mes in dados[ano]:
        valores = dados[ano][mes]
        media = sum(valores) / len(valores)
    return media



def mais_manchas(dados, ano_inicio, ano_fim):
    # Encontra o mês com maior média de manchas solares no intervalo especificado
    maior_media = 0
    ano_max = mes_max = 0

    for ano in range(ano_inicio, ano_fim + 1):
        # Verifica se o ano existe nos dados
        if ano in dados:
            for mes in dados[ano]:
                media = media_mensal(dados, ano, mes)
                # Atualiza se encontrar um mês com maior média
                if media > maior_media:
                    maior_media = media
                    ano_max, mes_max = ano, mes

    return ano_max, mes_max, round(maior_media, 2)



def max_min_manchas(dados, ano_inicio, ano_fim):
    # Calcula o máximo e mínimo de manchas solares (média mensal) no intervalo especificado
    todos_valores = []

    for ano in range(ano_inicio, ano_fim + 1):
        # Verifica se o ano existe nos dados
        if ano in dados:
            for mes in dados[ano]:
                todos_valores.append(media_mensal(dados, ano, mes))

    maximo = minimo = None
    if todos_valores:
        # Calcula máximo e mínimo se houver valores
        maximo = max(todos_valores)
        minimo = min(todos_valores)

    return maximo, minimo



def desvio_padrao_mensal(dados, ano, mes):
    # Calcula o desvio padrão amostral (n-1) para um mês específico
    dp = 0
    if ano in dados and mes in dados[ano]:
        valores = dados[ano][mes]
        n = len(valores)
        if n >= 2:
            media = media_mensal(dados, ano, mes)
            dp = math.sqrt(sum((x - media) ** 2 for x in valores) / (n - 1))
    return dp



def desvio_padrao_populacional_mensal(dados, ano, mes):
    # Calcula o desvio padrão populacional (n) para um mês específico
    dp = 0
    if ano in dados and mes in dados[ano]:
        valores = dados[ano][mes]
        n = len(valores)
        if n > 0:
            media = media_mensal(dados, ano, mes)
            dp = math.sqrt(sum((x - media) ** 2 for x in valores) / n)
    return dp



def medias_do_ano(dados_diarios, ano):
    # Calcula e imprime as médias mensais para um ano específico
    if ano not in dados_diarios:
        print(f"Ano {ano} não encontrado nos dados.")
        return {}

    medias = {}
    # Calcula a média para cada mês do ano
    for mes in sorted(dados_diarios[ano].keys()):
        medias[mes] = round(media_mensal(dados_diarios, ano, mes), 2)

    print(f"\nMédias mensais do ano {ano}:")
    # Imprime as médias mensais formatadas
    for mes, media in medias.items():
        print(f"Mês {mes:02d}: {media}")

    return medias



def media_suavizada_intervalo(dados_mensais, ano_inicio, ano_fim):
    # Calcula a média suavizada de 13 meses para o intervalo especificado

    datas_e_valores = []
    # Armazena datas e valores mensais em formato ordenável

    for ano in sorted(dados_mensais):
        # Monta lista com os meses do intervalo solicitado
        if ano_inicio <= ano <= ano_fim:
            # Se o ano está dentro do intervalo principal, adiciona todos os meses
            for mes in sorted(dados_mensais[ano]):
                datas_e_valores.append({"data": dt.date(ano, mes, 15), "valor": dados_mensais[ano][mes]})

        # Adiciona também os meses do ano anterior e posterior ao intervalo.
        # (é necessário pois a média suavizada de 13 meses usa 6 meses antes e 6 depois)
        elif ano == ano_inicio - 1 or ano == ano_fim + 1:
            for mes in sorted(dados_mensais[ano]):
                datas_e_valores.append({"data": dt.date(ano, mes, 15), "valor": dados_mensais[ano][mes]})

    # Cria DataFrame com as datas e valores
    df = pd.DataFrame(datas_e_valores).sort_values(by="data").reset_index(drop=True)

    if df.empty: # Sem dados disponíveis, retorna lista vazia
        return []

    # Calcula a média suavizada com janela de 13 meses
    janela = 13
    df["Suavizada"] = df["valor"].rolling(window=janela, center=True).mean()

    # Define o intervalo final para filtragem
    data_inicio = dt.date(ano_inicio, 1, 1)
    data_fim = dt.date(ano_fim, 12, 31)

    # Cria coluna booleana indicando quais meses estão dentro do intervalo
    df['DentroIntervalo'] = (df['data'] >= data_inicio) & (df['data'] <= data_fim)

    # Cria coluna booleana indicando quais meses estão dentro do intervalo
    return df[df['DentroIntervalo']]['Suavizada'].tolist()




def detectar_ciclos(dados_mensais):
    # Detecta ciclos solares identificando mínimos locais da média suavizada
    # e calcula a duração entre cada par de mínimos consecutivos.

    datas = [] # Armazena as datas representadas pelo dia 15 de cada mês
    valores = [] # Armazena os valores mensais correspondentes

    # Constrói uma série temporal completa ordenada por ano e mês
    for ano in sorted(dados_mensais):
        for mes in sorted(dados_mensais[ano]):
            try:
                datas.append(dt.date(ano, mes, 15))
                # Data centralizada no mês
                valores.append(dados_mensais[ano][mes])
                # Valor mensal correspondente
            except Exception:
                continue

    # Se não houver dados, não é possível detectar ciclos
    if not datas:
        return []

    # Cria DataFrame com datas e valores ordenados
    df = pd.DataFrame({"Data": datas, "Valor": valores}).sort_values("Data").reset_index(drop=True)

    # Calcula a média suavizada de 13 mese
    df["Suavizada"] = df["Valor"].rolling(window=13, center=True).mean()

    # Remove meses onde a média suavizada não pode ser calculada
    df_s = df.dropna(subset=["Suavizada"]).reset_index(drop=True)

    if df_s.empty:
        return []

    # Detecta mínimos locais dentro de uma janela de 12 meses
    minimos = []
    janela_min = 12

    # Percorre os dados suavizados para encontrar mínimos locais
    for i in range(len(df_s)):
        i0 = max(0, i - janela_min//2)
        i1 = min(len(df_s), i + janela_min//2 + 1)
        zona = df_s["Suavizada"].iloc[i0:i1]

        # Verifica se o ponto atual é o menor da janela
        if df_s["Suavizada"].iloc[i] == zona.min():

            # evita mínimos muito próximos (usa 7 anos como separador)
            if not minimos or (df_s["Data"].iloc[i] - minimos[-1]).days > (7 * 365):
                minimos.append(df_s["Data"].iloc[i])

    # construir ciclos mínimo-a-mínimo
    # cada ciclo começa em um mínimo e termina no próximo
    ciclos = []
    for i in range(len(minimos) - 1):
        inicio = minimos[i]
        fim = minimos[i+1]
        dur_anos = (fim - inicio).days / 365.25

        # Armazena os dados do ciclo detectado
        ciclos.append({
            "n": i + 1,
            "inicio": inicio,
            "fim": fim,
            "duracao": dur_anos
        })

    # Retorna a lista de ciclos detectados
    return ciclos




def comparar_ciclos(ciclos_calc, ciclos_oficiais_list):
    # Compara os ciclos solares calculados com os ciclos oficiais
    # Para cada ciclo, calcula a diferença entre as datas de início e fim.

    print("\n=== COMPARAÇÃO ENTRE CICLOS CALCULADOS E OFICIAIS ===")
    comparacoes = [] #Armazena os resultados da comparação

    for c in ciclos_calc:
        n = c["n"]
        # Número do ciclo calculado

        if n > len(ciclos_oficiais_list):
            # Caso não exista ciclo oficial correspondente
            comparacoes.append({"n": n, "calculado": c, "oficial": None, "diff_inicio_dias": None, "diff_fim_dias": None})
            print(f"\nCiclo {n}: calculado {c['inicio']} → {c['fim']} (duração {c['duracao']:.2f} anos) -- sem ciclo oficial correspondente.")
            continue

        oficial = ciclos_oficiais_list[n - 1]
        # Obtém o ciclo oficial correspondente pelo índice
        inicio_diff = (c["inicio"] - oficial["inicio"]).days if oficial["inicio"] else None
        # Diferença entre os inícios (em dias)

        fim_diff = None
        # Diferença entre os fins (em dias), se disponível
        if oficial["fim"]:
            fim_diff = (c["fim"] - oficial["fim"]).days

        # Impressão dos dados comparativos
        print(f"\nCiclo {n}:")
        print(f"  Calculado: {c['inicio']} → {c['fim']}  (duração {c['duracao']:.2f} anos)")
        print(f"  Oficial:   {oficial['inicio']} → {oficial['fim']}")
        print(f"  Diferença início: {inicio_diff} dias")
        if fim_diff is not None:
            print(f"  Diferença fim: {fim_diff} dias")

        comparacoes.append({
            #Armazena os dados da comparação
            "n": n,
            "calculado": c,
            "oficial": oficial,
            "diff_inicio_dias": inicio_diff,
            "diff_fim_dias": fim_diff
        })
    return comparacoes #Retorna a lista de comparações

# ---------------------------------------------------
# 5- FUNÇÃO PARA GERAR GRÁFICO (original)
# ---------------------------------------------------

def gerar_grafico(dados_diarios, dados_mensais, ano_inicio, ano_fim):
    #Gera um gráfico de manchas solares para o intervalo especificado
    #Gráfico contendo dados diários, média mensal e média suavizada (13 meses)
    #Utilizado na opção 4 do menu principal.

    # Converte dados diários em DataFrame
    registros_diarios = []
    for ano, meses in dados_diarios.items():
        for mes, valores in meses.items():
            for dia, valor in enumerate(valores, start=1):
                try:
                    # Inclui apenas o intervalo solicitado
                    if ano_inicio <= ano <= ano_fim:
                         registros_diarios.append([dt.date(ano, mes, dia), valor])
                except ValueError:
                    continue
    df_d = pd.DataFrame(registros_diarios, columns=["Data", "Sunspots"])

    # Converte dados mensais em DataFrame
    registros_mensais = []
    for ano, meses in dados_mensais.items():
        for mes, valor in meses.items():
            registros_mensais.append([dt.date(ano, mes, 15), valor])
    df_m = pd.DataFrame(registros_mensais, columns=["Data", "Sunspots"])

    # Define as datas limite do intervalo solicitado pelo usuário
    data_inicio = dt.date(ano_inicio, 1, 1)
    data_fim = dt.date(ano_fim, 12, 31)

    # Filtra o DataFrame diário para manter apenas valores dentro do intervalo
    df_d = df_d[(df_d["Data"] >= data_inicio) & (df_d["Data"] <= data_fim)]
    # Cria uma cópia ordenada do DataFrame mensal para não alterar o original
    df_m_completo = df_m.sort_values("Data").copy()
    
    # Calcula a média suavizada de 13 meses
    df_m_completo["Suavizada"] = df_m_completo["Sunspots"].rolling(window=13, center=True).mean()
    df_m = df_m_completo[(df_m_completo["Data"] >= data_inicio) & (df_m_completo["Data"] <= data_fim)]

    # Configuração do gráfico
    plt.figure(figsize=(14, 6), dpi=120)
    plt.plot(df_d["Data"], df_d["Sunspots"], color='gold', linewidth=0.4, alpha=0.6, label='Diário')
    plt.plot(df_m["Data"], df_m["Sunspots"], color='blue', linewidth=1.5, label='Média Mensal')
    plt.plot(df_m["Data"], df_m["Suavizada"], color='red', linewidth=2.0, label='Média Suavizada (13 meses)')
    plt.title(f"Número de Manchas Solares ({ano_inicio}–{ano_fim})")
    plt.xlabel("Ano")
    plt.ylabel("Número de manchas solares")
    plt.legend(loc="upper right")
    plt.grid(True, linestyle='--', alpha=0.5)

    # Ajustes do eixo X para marcar anos
    ax = plt.gca()
    anos_visiveis = ano_fim - ano_inicio
    if anos_visiveis <= 20:
        ax.xaxis.set_major_locator(mdates.YearLocator(1))
    elif anos_visiveis <= 100:
        ax.xaxis.set_major_locator(mdates.YearLocator(5))
    else:
        ax.xaxis.set_major_locator(mdates.YearLocator(20))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

    # Ajustar limites do eixo X
    plt.xlim([data_inicio, data_fim])
    plt.gcf().autofmt_xdate(rotation=45)
    plt.tight_layout()
    plt.show() 

    #-----------------------------




def grafico_ciclos_solares(dados_mensais):
    #Gera um gráfico contendo média mensal das manchas solares, média suavizada (janela de 13 meses),
    #Linhas verticais indicando os mínimos detectados (início dos ciclos calculados),
    #Linhas verticais indicando os ciclos oficiais (pontilhadas) e numeração dos ciclos calculados e oficiais.
    #Utilizado na opção 12 do menu principal.
   
    # Listas auxiliares para armazenar datas e valores mensais em ordem cronológica
    datas = []
    valores = []

    # Constrói as datas (15 de cada mês) e os valores corres­pondentes
    for ano in sorted(dados_mensais):
        for mes in sorted(dados_mensais[ano]):
            try:
                # Cada mês é representado pelo dia 15 para centralizar no gráfico
                datas.append(dt.date(ano, mes, 15))
                valores.append(dados_mensais[ano][mes])
            except Exception: #Ignora meses inválidos ou erros de data
                continue

    # Se não houver dados, o gráfico não pode ser gerado
    if not datas:
        print("Nenhum dado mensal disponível para plotagem de ciclos.")
        return

    # Cria DataFrame ordenado com os dados mensais
    df = pd.DataFrame({"Data": datas, "Mensal": valores}).sort_values("Data").reset_index(drop=True)
    # Calcula a média suavizada (janela de 13 meses)
    df["Suavizada"] = df["Mensal"].rolling(window=13, center=True).mean()

    # Detecta os ciclos calculados e compara com os ciclos oficiais
    ciclos_calc = detectar_ciclos(dados_mensais)
    comparar_ciclos(ciclos_calc, ciclos_oficiais)

    #Preparação da imagem
    plt.figure(figsize=(15, 6), dpi=120)
    # Curva da média mensal
    plt.plot(df["Data"], df["Mensal"], linewidth=1.2, label="Média Mensal")
    # Curva da média suavizada
    plt.plot(df["Data"], df["Suavizada"], linewidth=2.0, label="Média Suavizada (13 meses)")

    # marcar mínimos calculados (início de ciclo)
    for c in ciclos_calc:
        plt.axvline(c["inicio"], color='green', linestyle='--', linewidth=1.2, alpha=0.9)
        plt.text(c["inicio"], max(df["Suavizada"].dropna()) * 0.85, f"C{c['n']}", rotation=90, color='green', va='top')

    # marcar inícios oficiais (se houver)
    for of in ciclos_oficiais:
        if of["inicio"] is not None:
            plt.axvline(of["inicio"], color='black', linestyle=':', linewidth=1, alpha=0.6)
            plt.text(of["inicio"], max(df["Suavizada"].dropna()) * 0.95, f"O{of['n']}", rotation=90, color='black', va='top', fontsize=8)

    # Configurações do gráfico
    plt.title("Ciclos Solares Detectados — Média Mensal e Média Suavizada")
    plt.xlabel("Ano")
    plt.ylabel("Número de manchas solares")
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.4)

    # Ajustes do eixo X para marcar anos a cada 5 anos
    ax = plt.gca()
    ax.xaxis.set_major_locator(mdates.YearLocator(5))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

    # Ajustar limites do eixo X
    plt.gcf().autofmt_xdate(rotation=45)
    plt.tight_layout()

    # Exibir gráfico
    plt.show()

# ---------------------------------------------------
# TABELA DE CICLOS OFICIAIS - usada para comparação
# --------------------------------------------------- 

ciclos_oficiais = [
    {"n": 1, "inicio": dt.date(1755, 2, 1), "fim": dt.date(1766, 6, 1)},
    {"n": 2, "inicio": dt.date(1766, 6, 1), "fim": dt.date(1775, 6, 1)},
    {"n": 3, "inicio": dt.date(1775, 6, 1), "fim": dt.date(1784, 9, 1)},
    {"n": 4, "inicio": dt.date(1784, 9, 1), "fim": dt.date(1798, 5, 1)},
    {"n": 5, "inicio": dt.date(1798, 5, 1), "fim": dt.date(1810, 12, 1)},
    {"n": 6, "inicio": dt.date(1810, 12, 1), "fim": dt.date(1823, 5, 1)},
    {"n": 7, "inicio": dt.date(1823, 5, 1), "fim": dt.date(1833, 11, 1)},
    {"n": 8, "inicio": dt.date(1833, 11, 1), "fim": dt.date(1843, 7, 1)},
    {"n": 9, "inicio": dt.date(1843, 7, 1), "fim": dt.date(1856, 12, 1)},
    {"n": 10, "inicio": dt.date(1856, 12, 1), "fim": dt.date(1867, 12, 1)},
    {"n": 11, "inicio": dt.date(1867, 12, 1), "fim": dt.date(1878, 3, 1)},
    {"n": 12, "inicio": dt.date(1878, 3, 1), "fim": dt.date(1890, 12, 1)},
    {"n": 13, "inicio": dt.date(1890, 12, 1), "fim": dt.date(1902, 1, 1)},
    {"n": 14, "inicio": dt.date(1902, 1, 1), "fim": dt.date(1913, 7, 1)},
    {"n": 15, "inicio": dt.date(1913, 7, 1), "fim": dt.date(1923, 8, 1)},
    {"n": 16, "inicio": dt.date(1923, 8, 1), "fim": dt.date(1933, 9, 1)},
    {"n": 17, "inicio": dt.date(1933, 9, 1), "fim": dt.date(1944, 2, 1)},
    {"n": 18, "inicio": dt.date(1944, 2, 1), "fim": dt.date(1954, 4, 1)},
    {"n": 19, "inicio": dt.date(1954, 4, 1), "fim": dt.date(1964, 10, 1)},
    {"n": 20, "inicio": dt.date(1964, 10, 1), "fim": dt.date(1976, 3, 1)},
    {"n": 21, "inicio": dt.date(1976, 3, 1), "fim": dt.date(1986, 9, 1)},
    {"n": 22, "inicio": dt.date(1986, 9, 1), "fim": dt.date(1996, 5, 1)},
    {"n": 23, "inicio": dt.date(1996, 5, 1), "fim": dt.date(2008, 12, 1)},
    {"n": 24, "inicio": dt.date(2008, 12, 1), "fim": dt.date(2019, 12, 1)},
    {"n": 25, "inicio": dt.date(2019, 12, 1), "fim": None},
]

# ---------------------------------------------------
# 6- MENU PRINCIPAL
# ---------------------------------------------------
def menu():
    print("\n=== ANÁLISE DE MANCHAS SOLARES ===")
    print("1. Contar dias sem manchas solares (mês específico)")
    print("2. Calcular média mensal (mês específico)")
    print("3. Calcular desvio padrão amostral (mês específico)")
    print("4. Mostrar gráfico de manchas solares (intervalo)")
    print("5. Mês com mais dias sem manchas (intervalo de datas)")
    print("6. Mês com mais manchas solares (intervalo de datas)")
    print("7. Máximo e minimo de manchas solares (intervalo de datas)")
    print("8. Médias mensais de um ano")
    print("9. Desvio padrão (populacional/amostral) de um mês")
    print("10. Média suavizada no período (ano inicial / final)")
    print("11. Detectar ciclos solares - mínimos e duração (imprime resultados)")
    print("12. Gráfico exclusivo dos ciclos solares + comparação com oficiais")
    print("0. Sair")
    return input("Escolha uma opção: ")

# ---------------------------------------------------
# 7- PROGRAMA PRINCIPAL
# ---------------------------------------------------
def main():
    #Caminhos dos arquivos de dados
    arquivo_diario = "Arquivos/SN_d_tot_V2.0_0e52128c8d8331e5bcf4716367a5ebd3.txt"
    arquivo_mensal = "Arquivos/SN_m_tot_V2.0_8efa37cbecc218415d047c000d7069ab.txt"

    #Lê dados dos arquivos
    dados_diarios = ler_dados_diarios(arquivo_diario)
    dados_mensais = ler_dados_mensais(arquivo_mensal)


    #Loop principal do menu
    opcao = " "
    while opcao != "0":
        opcao = menu()


        #Ao escolher a opção 1, o programa solicita um ano e um mês ao usuário e 
        # calcula a quantidade de dias sem manchas solares para esse mês.
        if opcao == "1":
            try:
                ano = int(input("Ano: "))
                mes = int(input("Mês (1-12): "))
                print("Dias sem manchas:", dias_sem_manchas(dados_diarios, ano, mes))
            except ValueError:
                #Tratamento de erro para entradas inválidas
                print("Entrada inválida. Digite um número inteiro para ano e mês.")



        #Ao escolher a opção 2, o programa solicita um ano e um mês ao usuário e calcula a média mensal para esse mês.
        elif opcao == "2":
            try:
                ano = int(input("Ano: "))
                mes = int(input("Mês (1-12): "))
                print("Média mensal:", round(media_mensal(dados_diarios, ano, mes), 2))
            except ValueError:
                #Tratamento de erro para entradas inválidas
                print("Entrada inválida. Digite um número inteiro para ano e mês.")



        #Ao escolher a opção 3, o programa solicita um ano e um mês ao usuário e calcula o desvio padrão amostral para esse mês.
        elif opcao == "3":
            try:
                ano = int(input("Ano: "))
                mes = int(input("Mês (1-12): "))
                print("Desvio padrão amostral (n-1):", round(desvio_padrao_mensal(dados_diarios, ano, mes), 2))
            except ValueError:
                #Tratamento de erro para entradas inválidas
                print("Entrada inválida. Digite um número inteiro para ano e mês.")




        #Ao escolher a opção 4, o programa solicita um ano inicial e um ano final ao usuário
        #E gera um gráfico de manchas solares para o intervalo definido.
        elif opcao == "4":
            try:
                ano_inicio = int(input("Ano inicial: "))
                ano_fim = int(input("Ano final: "))
                gerar_grafico(dados_diarios, dados_mensais, ano_inicio, ano_fim)
            except ValueError:
                #Tratamento de erro para entradas inválidas
                print("Entrada inválida. Digite números inteiros para os anos.")




        #Ao escolher a opção 5, o programa solicita um ano inicial e um ano final ao usuário e
        #calcula o mês com maior quantidade de dias sem manchas solares no intervalo definido.
        elif opcao == "5":
            try:
                inicio = int(input("Ano inicial: "))
                fim = int(input("Ano final: "))
                ano, mes, qtd = mais_dias_sem_manchas(dados_diarios, inicio, fim)
                if ano is not None:
                    print(f"O mês com mais dias sem manchas foi {mes:02d}/{ano}, com {qtd} dias sem manchas solares.")
                else:
                     print("Nenhum dado encontrado no intervalo.")
            except ValueError:
                #Tratamento de erro para entradas inválidas
                print("Entrada inválida. Digite números inteiros para os anos.")




        #Ao escolher a opção 6, o programa solicita um ano inicial e um ano final ao usuário e
        #calcula o mês com maior média de manchas solares no intervalo definido.
        elif opcao == "6":
            try:
                inicio = int(input("Ano inicial: "))
                fim = int(input("Ano final: "))
                ano, mes, media = mais_manchas(dados_diarios, inicio, fim)
                if ano != 0:
                    print(f"O mês com mais manchas foi {mes:02d}/{ano}, com média de {media} manchas solares.")
                else:
                    print("Nenhum dado encontrado no intervalo.")
            except ValueError:
                #Tratamento de erro para entradas inválidas
                print("Entrada inválida. Digite números inteiros para os anos.")




        #Ao escolher a opção 7, o programa solicita um ano inicial e um ano final ao usuário.
        #Calcula o máximo e o mínimo de manchas solares (média mensal) no intervalo definido.
        elif opcao == "7":
            try:
                inicio = int(input("Ano inicial: "))
                fim = int(input("Ano final: "))
                maximo, minimo = max_min_manchas(dados_diarios, inicio, fim)

                # Se não houver dados, mostra aviso
                if maximo is None or minimo is None:
                    print("Nenhum dado encontrado nesse intervalo. Verifique os anos digitados.")

                else:
                    # Só imprime se tiver valores válidos
                    print(f"Máximo de manchas (média mensal): {maximo:.2f}")
                    print(f"Mínimo de manchas (média mensal): {minimo:.2f}")
            except ValueError:
                #Tratamento de erro para entradas inválidas
                print("Entrada inválida. Digite números inteiros para os anos.")




        #Ao escolher a opção 8, o programa solicita um ano ao usuário e calcula as médias mensais para esse ano.
        elif opcao == "8":
            try:
                ano = int(input("Ano: "))
                medias_do_ano(dados_diarios, ano)
            except ValueError:
                #Tratamento de erro para entradas inválidas
                print("Entrada inválida. Digite um número inteiro para o ano.")




        #Ao escolher a opção 9, o programa solicita um ano e um mês ao usuário e
        #calcula o desvio padrão amostral ou populacional com base na escolha do usuário.
        elif opcao == "9":
            try:
                ano = int(input("Ano: "))
                mes = int(input("Mês (1-12): "))
                tipo = input("Tipo de desvio (Amostral - A / Populacional - P): ").upper()

                if tipo == 'A':
                    dp = desvio_padrao_mensal(dados_diarios, ano, mes)
                    print(f"Desvio padrão amostral (n-1): {dp:.2f}")
                elif tipo == 'P':
                    dp = desvio_padrao_populacional_mensal(dados_diarios, ano, mes)
                    print(f"Desvio padrão populacional (n): {dp:.2f}")
                else:
                    print("Opção de tipo inválida. Calculando o Desvio Padrão Amostral por padrão.")
                    dp = desvio_padrao_mensal(dados_diarios, ano, mes)
                    print(f"Desvio padrão amostral (n-1): {dp:.2f}")
            except ValueError:
                #Tratamento de erro para entradas inválidas
                print("Entrada inválida. Digite um número inteiro para ano e mês.")




        #Ao escolher a opção 10, o programa solicita um ano inicial e um ano final ao usuário e
        #Calcula a média suavizada de 13 meses para o intervalo definido.
        #Exibe a quantidade total de meses suavizados, menor e maior valor suavizado e
        #Os primeiros 10 valores suavizados como exemplo
        elif opcao == "10":
            try:
                inicio = int(input("Ano inicial: "))
                fim = int(input("Ano final: "))

                resultado_suavizado = media_suavizada_intervalo(dados_mensais, inicio, fim)
                valores_validos = [v for v in resultado_suavizado if v is not None]

                if valores_validos:
                    print(f"\n--- Média Suavizada (13 meses) de {inicio} a {fim} ---")
                    print(f"Total de {len(valores_validos)} meses suavizados calculados.")
                    print(f"Menor valor suavizado: {min(valores_validos):.2f}")
                    print(f"Maior valor suavizado: {max(valores_validos):.2f}")
                    print("\nExemplo dos primeiros 10 valores suavizados no intervalo:")
                    print([round(v, 2) if v is not None else None for v in resultado_suavizado[:10]])
                    print("\nNone: não há dados suficientes para a janela de 13 meses.")
                else:
                    print("Nenhum valor suavizado válido encontrado no intervalo. Verifique os anos digitados.")
            except ValueError:
                #Tratamento de erro para entradas inválidas
                print("Entrada inválida. Digite números inteiros para os anos.")




        #Ao escolher a opção 11, o programa detecta ciclos solares com base nos 
        #mínimos da média suavizada de 13 meses e imprime os resultados.
        elif opcao == "11":
            ciclos_list = detectar_ciclos(dados_mensais)
            if not ciclos_list:
                #Mensagem de erro caso não tenha detectado ciclos
                print("Não foi possível detectar ciclos.")
            else:
                print("\n--- CICLOS DETECTADOS ---")
                for c in ciclos_list:
                    print(f"Ciclo {c['n']}: {c['inicio']} - {c['fim']} ({c['duracao']:.2f} anos)")




        #Ao escolher a opção 12, o programa gera um gráfico exclusivo que mostra os ciclos solares detectados.
        elif opcao == "12":
            grafico_ciclos_solares(dados_mensais)



        #Ao escolher a opção 0, o programa exibe uma mensagem de encerramento e sai do loop principal.
        elif opcao == "0":
            print("Encerrando programa.")
            opcao = "0"



        #Caso o usuário insira algo além de 0 a 12, o programa informa que a opção é inválida.
        else:
            print("Opção inválida!")

# ---------------------------------------------------
# 8- EXECUÇÃO DO PROGRAMA
# ---------------------------------------------------
if __name__ == "__main__":
    main()
