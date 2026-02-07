# 🗺️ UrbisLogos: Simulador de Rotas Reais

> **Status do Projeto:** ⚠️ MVP (Mínimo Produto Viável)
> O **UrbisLogos** é uma plataforma educacional e visual que transforma dados reais do OpenStreetMap em grafos navegáveis, permitindo a simulação interativa de algoritmos de busca de caminho (Pathfinding) em ambientes urbanos.

---

## 🕹️ Como Funciona o Software

O UrbisLogos foi projetado para ser intuitivo e educativo:

1. **Inicialização Padrão:** Ao abrir, o sistema carrega automaticamente o mapa de **Jacundá, Pará**, garantindo que você comece com um cenário pronto para teste.
2. **Pesquisa Dinâmica:** Você pode carregar qualquer localidade do mundo através da barra de busca.
* *Dica:* Utilize o formato `Cidade, Estado` (ex: `Curitiba, Paraná` ou `Paris, France`). O sistema utiliza a biblioteca **OSMnx** para baixar e processar o novo grafo.


3. **Seleção de Pontos:** * **1º Clique:** Define a Origem (marcador verde).
* **2º Clique:** Define o Destino (marcador vermelho).


4. **Simulação:** Escolha entre os algoritmos no painel e veja o processo de busca (nós visitados) antes da renderização do caminho final.

---

## 🧠 Fundamentação Teórica

O projeto atua em três pilares da ciência da computação:

* **Abstração Geoespacial:** Conversão de dados brutos do OpenStreetMap em uma estrutura de `MultiDiGraph` (Grafo Direcionado) onde cruzamentos são nós e ruas são arestas.
* **Algoritmos de Caminho Mínimo:** * **Dijkstra:** Busca exaustiva baseada puramente no custo acumulado (distância).
* **A-Star (A*):** Busca otimizada que utiliza a **Fórmula de Haversine** (distância esférica em linha reta) como heurística para guiar o algoritmo.


* **Sistemas de Informação Geográfica (GIS):** Implementação de funções matemáticas para projetar coordenadas esféricas (Latitude/Longitude) no plano cartesiano 2D do Pygame (Pixels).

---

## 🧱 Desafios de Engenharia

### 1. Conversão de Coordenadas em Arestas

A Terra é uma esfera, mas a tela do computador é um plano. O maior desafio técnico foi criar um motor de projeção que:

* Mapeasse coordenadas globais para pixels locais mantendo o **Aspect Ratio** da cidade (evitando que as ruas parecessem esticadas).
* Implementasse a **Interatividade Reversa**: identificar qual nó do grafo geográfico corresponde ao pixel exato onde o usuário clicou.

### 2. Performance em Cidades Grandes (Limitação de MVP)

Como este é um MVP, a renderização é processada diretamente pela CPU a cada frame.

* **O Desafio:** Em cidades com alta densidade de vias (milhares de arestas), o custo de desenho vetorial do Pygame aumenta linearmente, o que pode causar quedas de FPS durante o movimento da câmera (Zoom/Pan).
* **Conclusão:** O projeto é ideal para o estudo de bairros e cidades de pequeno/médio porte, demonstrando visualmente o "gargalo" de processamento gráfico em aplicações de larga escala.

---

## 🛠️ Tecnologias Utilizadas

* **Python 3.10+**
* **Pygame:** Interface e motor gráfico.
* **OSMnx:** Extração de dados urbanos.
* **NetworkX:** Lógica de grafos e algoritmos.
* **Pandas:** Manipulação de dados geoespaciais.

---

## 🚀 Como Baixar e Rodar

### 1. Pré-requisitos

Certifique-se de ter o Python instalado (versão 3.10 ou superior). É recomendável usar um ambiente virtual (`venv`).

### 2. Instalação

Clone o repositório e instale as bibliotecas necessárias:

```bash
# Instalar dependências
pip install pygame osmnx networkx pandas

```

### 3. Execução

Inicie a aplicação rodando o arquivo principal:

```bash
python main.py

```

---

## 🔮 Roadmap e Melhorias
Para evoluir este MVP, focaremos em três pilares de escalabilidade e experiência do utilizador:

**1. Performance em Larga Escala**

**Spatial Culling:** Implementar indexação espacial para processar e desenhar apenas os elementos visíveis na câmara, permitindo o suporte fluido a metrópoles.

**Renderização Híbrida:** Utilizar superfícies de cache para o mapa estático, reduzindo o uso de CPU ao redesenhar apenas os elementos dinâmicos (rotas e marcadores).

**2. Eficiência de Dados e Busca**

**Processamento Assíncrono (Threading):** Realizar o download e a conversão de novos mapas em segundo plano, eliminando o congelamento da interface durante buscas.

**Geocodificação Inteligente:** Adicionar sugestões (autocomplete) na busca de cidades para evitar erros de digitação e melhorar a integração com a API do OSM.

**3. Inteligência de Rota**

**Heurística de Tempo Real:** Integrar o limite de velocidade das vias no cálculo de peso das arestas, permitindo que o A* encontre o caminho mais rápido e não apenas o mais curto.

**Suporte Multimodal:** Expandir o grafo para incluir ciclovias e caminhos pedonais.

---

### 👩‍💻 Autor

Desenvolvido por **Kesly Aquinoã** como um projeto de portfólio para demonstrar competências em algoritmos, estruturas de dados e desenvolvimento de interfaces gráficas.