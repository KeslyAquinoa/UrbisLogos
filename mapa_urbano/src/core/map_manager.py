import osmnx as ox
import networkx as nx

class MapManager:
    def __init__(self, city_name="Jacundá, Pará, Brazil"):
        self.city_name = city_name # Cidade padrão definida no projeto
        self.graph = None
        self.buildings = None
        
    def load_map(self, city_name=None):
        if city_name:
         self.city_name = city_name
        # Baixa o mapa focado no centro urbano.
        print(f"Buscando centro urbano de: {self.city_name}...")
        try:
            # Baixa um raio de 2.5km ao redor do endereço para melhor visualização
            self.graph = ox.graph_from_address(
                self.city_name, 
                dist=3000, 
                network_type="drive"
            )
            
            # Adiciona velocidades e tempos de viagem com fallback para estabilidade
            self.graph = ox.add_edge_speeds(self.graph, fallback=40)
            self.graph = ox.add_edge_travel_times(self.graph)
            self.buildings = ox.features_from_address(self.city_name, tags={'building': True}, dist=1500)
            
            tags = {
                'amenity': ['hospital', 'school', 'marketplace', 'pharmacy'],
                'leisure': ['park', 'playground']
            }

            self.pois = ox.features_from_address(self.city_name, tags = tags, dist = 1500)

            print("Mapa carregado com sucesso!")
            return True
        except Exception as e:
            print(f"Erro ao carregar o mapa: {e}")
            return False

    def find_nearest_node(self, lon, lat):
        # Encontra o cruzamento (nó) mais próximo do clique.
        if self.graph:
            return ox.distance.nearest_nodes(self.graph, X=lon, Y=lat)
        return None
    
    def get_data(self):
        nodes, edges = ox.graph_to_gdfs(self.graph)
        return nodes, edges, self.buildings, self.pois

    def get_nodes_and_edges(self):
        # Converte o grafo para tabelas de dados (DataFrames).
        if self.graph:
            # Retorna nós e arestas para o renderizador
            nodes, edges = ox.graph_to_gdfs(self.graph)
            return nodes, edges
        return None, None
    
    def geocode_address(self, address):
        try:
            location = ox.geocode(address)
            return location[1], location[0]  # lon, lat
        except Exception as e:
            print(f"Erro ao localizar endereço: {e}")
            return None, None
