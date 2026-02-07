import pygame
import math

class Renderer:
    def __init__(self, width=1024, height=768):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("UrbisLogos 🎀 Performance Pro")

        # --- ESTADO DA CÂMERA ---
        self.zoom = 4.0
        self.target_zoom = 4.0
        self.min_zoom = 0.5
        self.max_zoom = 10.0
        self.offset_x = 0
        self.offset_y = 0

        # --- SISTEMA DE CACHE ---
        self.map_surface = None  
        self.last_view = (None, None, None) 
        self.poi_hitboxes = [] 
        self.drawn_labels = set()
        self.last_label_positions = []
        self.min_label_distance = 100 

        # --- CORES ---
        self.COLOR_BG = (255, 240, 245)
        self.COLOR_STREET = (180, 210, 230)
        self.COLOR_BUILDING = (235, 225, 240)
        self.COLOR_START = (255, 105, 180)
        self.COLOR_END = (147, 112, 219)
        self.COLOR_VISITED = (255, 182, 193)
        self.COLOR_FINAL_PATH = (255, 20, 147)
        self.font = pygame.font.SysFont("Arial", 12)

        # --- ÍCONES ---
        self.poi_icons = {
            "hospital": pygame.image.load("assets/icons/hospital.png").convert_alpha(),
            "school": pygame.image.load("assets/icons/school.png").convert_alpha(),
            "pharmacy": pygame.image.load("assets/icons/pharmacy.png").convert_alpha(),
            "marketplace": pygame.image.load("assets/icons/marketplace.png").convert_alpha(),
            "park": pygame.image.load("assets/icons/park.png").convert_alpha(),
        }
        self.poi_icons_cache = {}
        for name, icon in self.poi_icons.items():
            self.poi_icons_cache[name] = {
                14: pygame.transform.smoothscale(icon, (14, 14)),
                22: pygame.transform.smoothscale(icon, (22, 22)),
                30: pygame.transform.smoothscale(icon, (30, 30)),
            }

    def _get_bounds(self, nodes):
        return {'min_x': nodes.x.min(), 'max_x': nodes.x.max(), 'min_y': nodes.y.min(), 'max_y': nodes.y.max()}

    def project_coords(self, lon, lat, bounds):
        padding = 50
        view_w = (self.width - 2 * padding) * self.zoom
        view_h = (self.height - 2 * padding) * self.zoom
        x = padding + ((lon - bounds["min_x"]) / (bounds["max_x"] - bounds["min_x"]) * view_w) + self.offset_x
        y = (self.height - padding) - ((lat - bounds["min_y"]) / (bounds["max_y"] - bounds["min_y"]) * view_h) + self.offset_y
        return int(x), int(y)

    def screen_to_geo(self, x, y, nodes):
        bounds = self._get_bounds(nodes)
        padding = 50
        view_w = (self.width - 2 * padding) * self.zoom
        view_h = (self.height - 2 * padding) * self.zoom
        lon = ((x - self.offset_x - padding) / view_w) * (bounds["max_x"] - bounds["min_x"]) + bounds["min_x"]
        lat = bounds["min_y"] - ((y - self.offset_y - (self.height - padding)) / view_h) * (bounds["max_y"] - bounds["min_y"])
        return lon, lat

    def _can_draw_label(self, pos):
        for px, py in self.last_label_positions:
            if math.hypot(pos[0] - px, pos[1] - py) < self.min_label_distance:
                return False
        return True

    def update_cache(self, nodes, edges, buildings, pois):
        current_view = (round(self.zoom, 2), int(self.offset_x), int(self.offset_y))
        if current_view == self.last_view and self.map_surface:
            return 

        self.last_view = current_view
        self.map_surface = pygame.Surface((self.width, self.height))
        self.map_surface.fill(self.COLOR_BG)
        bounds = self._get_bounds(nodes)
        self.poi_hitboxes.clear()
        self.drawn_labels.clear()
        self.last_label_positions.clear()

        # 1. Prédios
        if buildings is not None:
            for _, bld in buildings.iterrows():
                if bld.geometry and bld.geometry.geom_type == "Polygon":
                    pts = [self.project_coords(c[0], c[1], bounds) for c in bld.geometry.exterior.coords]
                    if any(-100 < p[0] < self.width + 100 for p in pts):
                        pygame.draw.polygon(self.map_surface, self.COLOR_BUILDING, pts)

        # 2. Ruas e Nomes
        for _, edge in edges.iterrows():
            if "geometry" in edge and edge["geometry"]:
                pts = [self.project_coords(c[0], c[1], bounds) for c in edge["geometry"].coords]
                if len(pts) > 1:
                    pygame.draw.lines(self.map_surface, self.COLOR_STREET, False, pts, 3)
                    
                    if "name" in edge and isinstance(edge["name"], str):
                        highway = edge.get("highway", "residential")
                        z_min = {"motorway": 1.5, "trunk": 1.8, "primary": 2.2, "secondary": 3.0}.get(highway if isinstance(highway, str) else highway[0], 4.2)
                        
                        if self.zoom >= z_min:
                            pos = pts[len(pts)//2]
                            if (0 < pos[0] < self.width and 0 < pos[1] < self.height and 
                                edge["name"] not in self.drawn_labels and self._can_draw_label(pos)):
                                txt = self.font.render(edge["name"], True, (110, 140, 160))
                                self.map_surface.blit(txt, txt.get_rect(center=pos))
                                self.drawn_labels.add(edge["name"])
                                self.last_label_positions.append(pos)

        # 3. POIs
        if pois is not None:
            size = 30 if self.zoom > 4 else (22 if self.zoom > 2 else 14)
            for _, poi in pois.iterrows():
                pos = self.project_coords(poi.geometry.centroid.x, poi.geometry.centroid.y, bounds)
                if 0 < pos[0] < self.width and 0 < pos[1] < self.height:
                    key = poi.get("amenity") or poi.get("leisure")
                    if key in self.poi_icons_cache:
                        icon = self.poi_icons_cache[key][size]
                        rect = icon.get_rect(center=pos)
                        self.map_surface.blit(icon, rect)
                        self.poi_hitboxes.append((rect, poi.get("name") or "Local"))

    def draw_map(self):
        if self.map_surface: self.screen.blit(self.map_surface, (0, 0))

    def handle_poi_hover(self):
        mx, my = pygame.mouse.get_pos()
        for rect, name in self.poi_hitboxes:
            if rect.collidepoint(mx, my):
                self.draw_tooltip(name, mx, my)
                break

    def center_camera(self, nodes):
        bounds = self._get_bounds(nodes)
        mid_lon, mid_lat = (bounds["min_x"] + bounds["max_x"]) / 2, (bounds["min_y"] + bounds["max_y"]) / 2
        self.offset_x = self.offset_y = 0
        px, py = self.project_coords(mid_lon, mid_lat, bounds)
        self.offset_x, self.offset_y = (self.width / 2) - px, (self.height / 2) - py

    # def center_on_node(self, nodes, node_id):
    #     if node_id in nodes.index:
    #         n = nodes.loc[node_id]
    #         px, py = self.project_coords(n["x"], n["y"], self._get_bounds(nodes))
    #         self.offset_x += (self.width / 2) - px
    #         self.offset_y += (self.height / 2) - py
    #         px, py = self.project_coords(n["x"], n["y"], self._get_bounds(nodes))
    #         self.offset_x, self.offset_y = (self.width / 2) - px, (self.height / 2) - py

    def draw_markers(self, nodes, start, end):
        bounds = self._get_bounds(nodes)
        for n_id, color in [(start, self.COLOR_START), (end, self.COLOR_END)]:
            if n_id:
                pos = self.project_coords(nodes.loc[n_id]["x"], nodes.loc[n_id]["y"], bounds)
                pygame.draw.circle(self.screen, color, pos, 10)
                pygame.draw.circle(self.screen, (255, 255, 255), pos, 12, 2)

    def draw_final_path(self, nodes, path):
        if len(path) < 2: return
        bounds = self._get_bounds(nodes)
        pts = [self.project_coords(nodes.loc[n]["x"], nodes.loc[n]["y"], bounds) for n in path]
        pygame.draw.lines(self.screen, self.COLOR_FINAL_PATH, False, pts, 6)

    def draw_search_progress(self, nodes, visited):
        bounds = self._get_bounds(nodes)
        for n_id in visited:
            pos = self.project_coords(nodes.loc[n_id]["x"], nodes.loc[n_id]["y"], bounds)
            pygame.draw.circle(self.screen, self.COLOR_VISITED, pos, 4)

    def draw_tooltip(self, text, x, y):
        txt = pygame.font.SysFont("Arial", 13, bold=True).render(text, True, (40, 40, 40))
        r = txt.get_rect(topleft=(x + 12, y + 12))
        bg = r.inflate(12, 12)
        pygame.draw.rect(self.screen, (255, 255, 255), bg, border_radius=6)
        pygame.draw.rect(self.screen, (180, 180, 180), bg, 1, border_radius=6)
        self.screen.blit(txt, r)

    def draw_loading(self, text="Aguarde..."):
        self.screen.fill(self.COLOR_BG)
        lbl = pygame.font.SysFont("Arial", 26, bold=True).render(text, True, (147, 112, 219))
        self.screen.blit(lbl, lbl.get_rect(center=(self.width//2, self.height//2)))
        pygame.display.flip() 