import random
import math

def gerar_matriz_distancias(num_cidades):
    pontos = [(random.randint(0, 200), random.randint(0, 200)) for _ in range(num_cidades)]
    matriz = [[0] * num_cidades for _ in range(num_cidades)]
    for i in range(num_cidades):
        for j in range(i, num_cidades):
            dist = math.sqrt((pontos[i][0] - pontos[j][0])**2 + (pontos[i][1] - pontos[j][1])**2)
            matriz[i][j] = matriz[j][i] = int(dist)
    return matriz

def calcular_distancia(caminho, distancias):
    distancia_total = 0
    for i in range(len(caminho)):
        origem = caminho[i]
        destino = caminho[(i + 1) % len(caminho)]
        distancia_total += distancias[origem][destino]
    return distancia_total

def fitness_padrao(caminho, distancias):
    return 1 / calcular_distancia(caminho, distancias)

def gerar_populacao(tamanho_pop, cidades):
    populacao = []
    for _ in range(tamanho_pop):
        individuo = cidades[:]
        random.shuffle(individuo)
        populacao.append(individuo)
    return populacao

def selecao_torneio(populacao, distancias, k=3):
    competidores = random.sample(populacao, k)
    competidores.sort(key=lambda ind: fitness_padrao(ind, distancias), reverse=True)
    return competidores[0]

def crossover_ordem(pai, mae):
    tamanho = len(pai)
    filho = [None] * tamanho
    inicio, fim = sorted(random.sample(range(tamanho), 2))
    
    filho[inicio:fim] = pai[inicio:fim]
    
    pos_mae = 0
    pos_filho = 0
    while None in filho:
        if pos_filho == inicio:
            pos_filho = fim
        
        gene_mae = mae[pos_mae]
        if gene_mae not in filho:
            filho[pos_filho] = gene_mae
            pos_filho += 1
        pos_mae += 1
        
    return filho

def mutacao(individuo, taxa_mutacao):
    if random.random() < taxa_mutacao:
        i, j = random.sample(range(len(individuo)), 2)
        individuo[i], individuo[j] = individuo[j], individuo[i]
    return individuo

def plotar_em_texto(historico_melhor, historico_media, titulo, largura=80):
    print("\n" + "=" * largura)
    print(titulo.center(largura))
    print("=" * largura)
    
    max_val = max(historico_media)
    min_val = min(historico_melhor)
    intervalo = max_val - min_val
    if intervalo == 0: intervalo = 1

    passo = max(1, len(historico_melhor) // 20) 

    for i in range(0, len(historico_melhor), passo):
        melhor = historico_melhor[i]
        media = historico_media[i]
        
        pos_melhor = int(((melhor - min_val) / intervalo) * (largura - 10))
        pos_media = int(((media - min_val) / intervalo) * (largura - 10))
        
        linha = [' '] * (largura - 8)
        
        if pos_melhor == pos_media:
            linha[min(pos_melhor, len(linha)-1)] = 'X' 
        else:
            linha[min(pos_melhor, len(linha)-1)] = 'B'
            linha[min(pos_media, len(linha)-1)] = 'M'
            
        print(f"G{i+1:<4}|{''.join(linha)}|")
    
    print("-" * largura)
    print(f"Legenda: B = Melhor Distância, M = Distância Média, X = Sobreposição")
    print(f"Intervalo de Distância: de {min_val:.2f} (esquerda) a {max_val:.2f} (direita)")
    print("=" * largura)


def algoritmo_genetico(cidades, distancias, geracoes, tam_pop, taxa_mutacao, elitismo):

    populacao = gerar_populacao(tam_pop, cidades)
    historico_melhor = []
    historico_media = []
    
    for i in range(geracoes):
        populacao.sort(key=lambda ind: fitness_padrao(ind, distancias), reverse=True)
        
        distancias_pop = [calcular_distancia(ind, distancias) for ind in populacao]
        historico_melhor.append(min(distancias_pop))
        historico_media.append(sum(distancias_pop) / len(distancias_pop))
        
        nova_populacao = []

        if elitismo:
            nova_populacao.append(populacao[0])

        while len(nova_populacao) < tam_pop:
            pai = selecao_torneio(populacao, distancias)
            mae = selecao_torneio(populacao, distancias)
            filho = crossover_ordem(pai, mae)
            filho = mutacao(filho, taxa_mutacao)
            nova_populacao.append(filho)
        
        populacao = nova_populacao

    melhor_individuo = min(populacao, key=lambda ind: calcular_distancia(ind, distancias))
    return melhor_individuo, calcular_distancia(melhor_individuo, distancias), historico_melhor, historico_media

if __name__ == "__main__":
    
    print("--- EXECUÇÃO COM VISUALIZAÇÃO EM MODO TEXTO ---")
    distancias_5_cidades = [
        [0, 12, 3, 23, 1], [12, 0, 9, 18, 3], [3, 9, 0, 89, 56],
        [23, 18, 89, 0, 45], [1, 3, 56, 45, 0]
    ]
    cidades_5 = list(range(len(distancias_5_cidades)))
    nomes_cidades_5 = ['A', 'B', 'C', 'D', 'E']
    
    melhor_caminho, melhor_distancia, hist_melhor, hist_media = algoritmo_genetico(
        cidades=cidades_5, 
        distancias=distancias_5_cidades, 
        geracoes=500,
        tam_pop=100, 
        taxa_mutacao=0.02, 
        elitismo=True
    )
    
    caminho_letras = [nomes_cidades_5[i] for i in melhor_caminho]
    print("\n--- Resultado Final ---")
    print(f"Melhor caminho: {' -> '.join(caminho_letras)} -> {caminho_letras[0]}")
    print(f"Distância total: {melhor_distancia}")

    plotar_em_texto(hist_melhor, hist_media, "Evolução das Distâncias (5 Cidades)")