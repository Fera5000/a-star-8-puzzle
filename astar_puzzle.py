import heapq
import random


class Puzzle:
    def __init__(self, estado, pai=None, movimento="", g=0):
        self.estado = estado          
        self.pai = pai
        self.movimento = movimento
        self.g = g                    
        self.h = self.heuristica()    
        self.f = self.g + self.h      
    def heuristica(self):
        """Distância de Manhattan somada de todas as peças (exceto o 0)."""
        distancia = 0
        for i, valor in enumerate(self.estado):
            if valor == 0:
                continue
            pos_objetivo = OBJETIVO.index(valor)
            linha_atual, col_atual = divmod(i, 3)
            linha_obj, col_obj = divmod(pos_objetivo, 3)
            distancia += abs(linha_atual - linha_obj) + abs(col_atual - col_obj)
        return distancia

    def __lt__(self, outro):

        return self.f < outro.f

    def vizinhos(self):
        """Gera todos os estados alcançáveis movendo o espaço vazio (0)."""
        vizinhos = []
        idx0 = self.estado.index(0)
        linha, col = divmod(idx0, 3)

        movimentos = {
            "cima":     (-1, 0),
            "baixo":    (1, 0),
            "esquerda": (0, -1),
            "direita":  (0, 1),
        }

        for nome, (dl, dc) in movimentos.items():
            nova_linha, nova_col = linha + dl, col + dc
            if 0 <= nova_linha < 3 and 0 <= nova_col < 3:
                novo_idx = nova_linha * 3 + nova_col
                novo_estado = list(self.estado)
                novo_estado[idx0], novo_estado[novo_idx] = novo_estado[novo_idx], novo_estado[idx0]
                vizinhos.append(Puzzle(tuple(novo_estado), self, nome, self.g + 1))

        return vizinhos


OBJETIVO = (1, 2, 3, 4, 5, 6, 7, 8, 0)


def eh_soluvel(estado):
    """Verifica se o estado tem solução (paridade de inversões)."""
    seq = [x for x in estado if x != 0]
    inversoes = sum(
        1 for i in range(len(seq)) for j in range(i + 1, len(seq)) if seq[i] > seq[j]
    )
    return inversoes % 2 == 0


def gerar_puzzle_aleatorio():
    """
    Gera um estado inicial aleatório e GARANTIDAMENTE solúvel.

    Estratégia: embaralha os números até 0-8 até achar um arranjo
    que passe no teste de solubilidade (eh_soluvel).
    """
    numeros = list(range(9))  

    while True:
        random.shuffle(numeros)
        estado = tuple(numeros)
        if eh_soluvel(estado):
            return estado


def a_estrela(estado_inicial):
    if not eh_soluvel(estado_inicial):
        return None, 0

    inicio = Puzzle(estado_inicial, g=0)
    fronteira = []
    heapq.heappush(fronteira, inicio)

    visitados = {estado_inicial: 0}  
    nos_explorados = 0

    while fronteira:
        atual = heapq.heappop(fronteira)
        nos_explorados += 1

        if atual.estado == OBJETIVO:
            return reconstruir_caminho(atual), nos_explorados

        for vizinho in atual.vizinhos():
            if vizinho.estado not in visitados or vizinho.g < visitados[vizinho.estado]:
                visitados[vizinho.estado] = vizinho.g
                heapq.heappush(fronteira, vizinho)

    return None, nos_explorados


def reconstruir_caminho(no):
    caminho = []
    while no.pai is not None:
        caminho.append((no.movimento, no.estado))
        no = no.pai
    caminho.reverse()
    return caminho


def imprimir_estado(estado):
    for i in range(0, 9, 3):
        linha = estado[i:i + 3]
        print(" ".join(str(x) if x != 0 else " " for x in linha))
    print()


if __name__ == "__main__":
   
    estado_inicial = gerar_puzzle_aleatorio()

    print("Estado inicial (gerado aleatoriamente):")
    imprimir_estado(estado_inicial)

    caminho, nos_explorados = a_estrela(estado_inicial)

    if caminho is None:
        print("Este quebra-cabeça não tem solução.")
    else:
        print(f"Solução encontrada em {len(caminho)} movimentos "
              f"(explorando {nos_explorados} nós):\n")
        for movimento, estado in caminho:
            print(f"Mover: {movimento}")
            imprimir_estado(estado)



#Reflexão: qual a vantagem de checar a solubilidade antes de rodar o A*? 
#O que acontece com o tempo de execução ao tentar resolver um estado insolúvel? E em versões maiores, como o 15-Puzzle?

#Porque o A* não sabe de antemão que uma solução não existe — ele só descobre isso na marra, depois de esgotar todos os estados possíveis e não achar o objetivo em lugar nenhum. A checagem por paridade é tipo uma "prova por matemática" que resolve isso em milissegundos, em vez de deixar o algoritmo suar a camisa pra chegar na mesma conclusão.
#São trilhões de combinações possíveis, metade delas insolúveis. Tentar resolver um estado impossível sem checar antes faria o algoritmo simplesmente nunca terminar na prática — a memória acaba muito antes dele conseguir provar que não tem solução.