import sys
import math 
import osmnx as ox
import pygame
from core.map_manager import MapManager
from ui.renderer import Renderer
from ui.components import ControlPanel, SearchBar
from algorithms.search import dijkstra_step, a_start_step

def main():
    pygame.init()
    map_manager = MapManager()
    renderer = Renderer()
    panel = ControlPanel(renderer.width, renderer.height)
    
    search_bar = SearchBar(20, 20, 320, 40, "Cidade: ex: Paris, France")
    

    if not map_manager.load_map(): sys.exit()
    nodes, edges, buildings, pois = map_manager.get_data()
    renderer.center_camera(nodes)

    start_node = end_node = search_generator = None
    visited_nodes, final_path = set(), []
    algorithm_type, clock, running = "DIJKSTRA", pygame.time.Clock(), True
    mouse_down_pos, is_dragging = None, False

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False

            # --- BUSCAS POR TEXTO ---
            city_q = search_bar.handle_event(event)
            if city_q:
                renderer.draw_loading(f"Buscando {city_q}...")
                if map_manager.load_map(city_q):
                    nodes, edges, buildings, pois = map_manager.get_data()
                    renderer.center_camera(nodes)
                    start_node = end_node = None
                    visited_nodes.clear(); final_path.clear()

            # --- PAINEL E MOUSE ---
            action = panel.handle_event(event)
            if action == "SET_DIJKSTRA": algorithm_type = "DIJKSTRA"
            elif action == "SET_ASTAR": algorithm_type = "ASTAR"
            elif action == "CLEAR":
                start_node = end_node = search_generator = None
                visited_nodes.clear(); final_path.clear()
            elif action == "START":
                if start_node and end_node:
                    algo = dijkstra_step if algorithm_type == "DIJKSTRA" else a_start_step
                    search_generator = algo(map_manager.graph, start_node, end_node)

            if event.type == pygame.MOUSEWHEEL:
                if pygame.key.get_mods() & pygame.KMOD_CTRL:
                    old_z = renderer.zoom
                    renderer.target_zoom *= (1.15 if event.y > 0 else 0.85)
                    renderer.target_zoom = max(renderer.min_zoom, min(renderer.target_zoom, renderer.max_zoom))
                    scale = renderer.target_zoom / old_z
                    mx, my = pygame.mouse.get_pos()
                    renderer.offset_x = (renderer.offset_x - mx) * scale + mx
                    renderer.offset_y = (renderer.offset_y - my) * scale + my
                else:
                    renderer.offset_y += event.y * 30; renderer.offset_x -= event.x * 30

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_down_pos, is_dragging = event.pos, False
            if event.type == pygame.MOUSEMOTION and pygame.mouse.get_pressed()[0]:

                if math.hypot(event.pos[0]-mouse_down_pos[0], event.pos[1]-mouse_down_pos[1]) > 3:
                    is_dragging = True
                    renderer.offset_x -= event.rel[0]; renderer.offset_y -= event.rel[1]
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if not is_dragging and not panel.rect.collidepoint(event.pos):
                    lon, lat = renderer.screen_to_geo(event.pos[0], event.pos[1], nodes)
                    nearest = map_manager.find_nearest_node(lon, lat)
                    if start_node is None: start_node = nearest
                    elif end_node is None: end_node = nearest
                    else: start_node, end_node = nearest, None

        # --- UPDATE E DRAW ---
        renderer.zoom += (renderer.target_zoom - renderer.zoom) * 0.15
        if search_generator:
            try:
                _, visited_nodes, path = next(search_generator)
                if path: final_path, search_generator = path, None
            except StopIteration: search_generator = None

        renderer.update_cache(nodes, edges, buildings, pois)
        renderer.draw_map()
        if visited_nodes: renderer.draw_search_progress(nodes, visited_nodes)
        if final_path: renderer.draw_final_path(nodes, final_path)
        renderer.draw_markers(nodes, start_node, end_node)
        renderer.handle_poi_hover()

        panel.draw(renderer.screen)
        search_bar.draw(renderer.screen);
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__": main()