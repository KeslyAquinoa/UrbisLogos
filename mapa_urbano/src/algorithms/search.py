import heapq
import networkx as nx


def dijkstra_step(graph, start_node, end_node):
    # Implementação do Dijkstra que gera o estado a cada passo para a animação
    queue = [(0, start_node)]
    distances = {start_node: 0}
    predecessors = {start_node: None}
    visited = set()

    while queue:
        (dist, current) = heapq.heappop(queue)

        if current == end_node:
            break

        for neighbor, data in graph[current].items():
            # O peso é a distância real da rua
            weight = data[0].get("length", 1)
            new_dist = dist + weight

            if neighbor not in distances or new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                predecessors[neighbor] = current
                heapq.heappush(queue, (new_dist, neighbor))

    # Reconstroi o caminho final
    path = []
    curr = end_node
    while curr is not None:
        path.append(curr)
        curr = predecessors.get(curr)

    yield end_node, visited, path[::-1]

def a_start_step(graph, start_node, end_node):
    # Implementação do A* utilizando uma heurística de distância em linha reta
    # Heurística: distância euclidiana simples entre cordenadas
    def heuristic(u, v):
        x1, y1 = graph.nodes[u]['x'], graph.nodes[u]['y']
        x2, y2 = graph.nodes[v]['x'], graph.nodes[v]['y']
        return ((x1 - x2)**2 + (y1 - y2)**2)**0.5
    
     
    
    queue = [(0 + heuristic(start_node, end_node), 0, start_node)]
    distances = {start_node: 0}
    predecessors = {start_node: None}
    visited = set()

    while queue:
        (_, dist, current) = heapq.heappop(queue)

        if current in visited:
            continue

        visited.add(current)
        yield current, visited, None

        if current == end_node:
            break

        for neighbor, data in graph[current].items():
            weight = data[0].get('length', 1)
            new_dist = dist + weight

            if neighbor not in distances or new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                priority = new_dist + heuristic(neighbor, end_node)
                predecessors[neighbor] = current
                heapq.heappush(queue, (priority, new_dist, neighbor))

    path = []
    curr = end_node
    while curr is not None:
        path.append(curr)
        curr = predecessors.get(curr)

    yield end_node, visited, path[::-1]