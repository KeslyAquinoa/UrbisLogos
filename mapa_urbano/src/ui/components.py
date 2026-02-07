import pygame

class Button:
    def __init__(self, x, y, w, h, text, color, hover_color, action_id):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.action_id = action_id
        self.is_hovered = False
        self.is_active = False 
        self.font = pygame.font.SysFont("Arial", 14, bold=True)

    def draw(self, screen):
        # Feedback visual: muda de cor se o mouse estiver em cima
        draw_color = self.hover_color if self.is_hovered else self.color

        # Desenhe o corpo do botão com cantos arredondados
        pygame.draw.rect(screen, draw_color, self.rect, border_radius=8)
        # pygame.draw.rect(screen, (255, 255, 255), self.rect, 2,border_radius=8)

        # Borda especial se o botão estiver ativo (selecionado)
        border_color = (255, 215, 0) if self.is_active else (255, 255, 255)
        border_width = 4 if self.is_active else 2
        pygame.draw.rect(screen, border_color, self.rect, border_width, border_radius=8)

        # Centralizar o texto
        text_surf = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def check_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        return self.is_hovered
    
class ControlPanel:
    def __init__(self, screen_w, screen_h):
        self.height = 80
        self.rect = pygame.Rect(0, screen_h - self.height, screen_w, self.height)
        self.color = (255, 255, 255, 200)

        # Criando os botões
        btn_w, btn_h = 100, 40
        y_pos = self.rect.centery - (btn_h // 2)

        self.buttons = [
            Button(20, y_pos, btn_w, btn_h, "Dijkstra", (147, 112, 219), (180, 150, 240), "SET_DIJKSTRA"),
            Button(130, y_pos, btn_w, btn_h, "A*", (147, 112, 219), (180, 150, 240), "SET_ASTAR"),
            Button(screen_w - 230, y_pos, btn_w, btn_h, "Iniciar", (255, 105, 180), (255, 150, 200), "START"),
            Button(screen_w - 120, y_pos, btn_w, btn_h, "Limpar", (180, 180, 180), (210, 210, 210), "CLEAR")
        ]

    def draw(self, screen):
        # Desenha o painel inferior
        pygame.draw.rect(screen, (240, 240, 240), self.rect)
        pygame.draw.line(screen, (200, 200, 200), (0, self.rect.top), (self.rect.width, self.rect.top), 2)

        for btn in self.buttons:
            btn.draw(screen)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            for btn in self.buttons:
                btn.check_hover(event.pos)

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                for btn in self.buttons:
                    if btn.is_hovered:
                        return btn.action_id
        
        return None
    
class SearchBar:
    def __init__(self, x, y, w, h, placeholder=""):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = ""
        self.placeholder = placeholder
        self.active = False
        self.font = pygame.font.SysFont("Arial", 18)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)

        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                return self.text.strip()
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                if event.unicode.isprintable():
                    self.text += event.unicode
        return None

    def draw(self, screen):
        bg_color = (255, 255, 255) if self.active else (235, 235, 235)
        pygame.draw.rect(screen, bg_color, self.rect, border_radius=8)
        pygame.draw.rect(screen, (180, 180, 180), self.rect, 2, border_radius=8)

        if self.text:
            txt = self.text
            color = (40, 40, 40)
        else:
            txt = self.placeholder
            color = (140, 140, 140)

        text_surface = self.font.render(txt, True, color)
        screen.blit(text_surface, (self.rect.x + 10, self.rect.y + 8))
