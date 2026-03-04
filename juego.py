import random
import pygame

pygame.init()

ANCHO, ALTO = 800, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Meteor Dodge")
reloj = pygame.time.Clock()

fuente_titulo = pygame.font.Font(None, 64)
fuente_ui = pygame.font.Font(None, 36)
fuente_peq = pygame.font.Font(None, 28)

BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
AMARILLO = (255, 230, 80)
ROJO = (255, 90, 90)
GRIS = (200, 200, 200)
GRIS_OSC = (120, 120, 120)
AZUL = (80, 170, 255)


def texto_centrado(surface, texto, fuente, color, y):
    render = fuente.render(texto, True, color)
    x = (ANCHO - render.get_width()) // 2
    surface.blit(render, (x, y))


def clamp(v, mn, mx):
    return max(mn, min(mx, v))


def dibujar_fondo(surface, tick):
    surface.fill((10, 10, 20))

    for _ in range(120):
        x = random.randint(0, ANCHO - 1)
        y = random.randint(0, ALTO - 1)
        brillo = random.randint(140, 255)
        surface.set_at((x, y), (brillo, brillo, brillo))

    for _ in range(25):
        x = random.randint(0, ANCHO - 1)
        y = (random.randint(0, ALTO - 1) + (tick // 6)) % ALTO
        surface.set_at((x, y), (255, 255, 255))


class Vida:
    def __init__(self, vida):
        self.__vida = vida  # privado

    def quitar_vida(self, cantidad=10):
        self.__vida -= cantidad
        if self.__vida < 0:
            self.__vida = 0

    def mostrar(self):
        return self.__vida


class Jugador:
    def __init__(self):
        self.w, self.h = 54, 54
        self.x = (ANCHO - self.w) // 2
        self.y = ALTO - 90
        self.v = 6

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def update(self, keys):
        dx = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * self.v
        dy = (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * self.v
        self.x = clamp(self.x + dx, 0, ANCHO - self.w)
        self.y = clamp(self.y + dy, 0, ALTO - self.h)

    def draw(self, surface):
        cx = self.x + self.w // 2
        top = self.y
        left = self.x
        right = self.x + self.w
        bottom = self.y + self.h
        pygame.draw.polygon(surface, AZUL, [(cx, top), (right, bottom), (left, bottom)])
        pygame.draw.rect(
            surface,
            (220, 220, 255),
            (self.x + self.w * 0.38, self.y + self.h * 0.45, self.w * 0.24, self.h * 0.25),
        )


class Meteoro:
    def __init__(self, nivel=1):
        self.r = random.randint(12, 28)
        self.x = random.uniform(self.r, ANCHO - self.r)
        self.y = random.uniform(-600, -20)
        self.vy = random.uniform(2, 6) + (nivel - 1)
        self.vx = random.choice([0, 0, 0, 0, -2, 2, -1, 1])

    @property
    def rect(self):
        return pygame.Rect(int(self.x - self.r), int(self.y - self.r), self.r * 2, self.r * 2)

    def update(self):
        self.x += self.vx
        self.y += self.vy

        if self.x < self.r:
            self.x = self.r
            self.vx *= -1
        elif self.x > ANCHO - self.r:
            self.x = ANCHO - self.r
            self.vx *= -1

    def draw(self, surface):
        pygame.draw.circle(surface, GRIS, (int(self.x), int(self.y)), self.r)
        pygame.draw.circle(
            surface,
            GRIS_OSC,
            (int(self.x - self.r // 3), int(self.y - self.r // 3)),
            max(3, self.r // 4),
        )

    def fuera(self):
        return self.y - self.r > ALTO + 50


MENU = "MENU"
JUEGO = "JUEGO"
GAMEOVER = "GAMEOVER"

estado = MENU
puntos = 0
mejor = 0

jugador = Jugador()
meteoritos = []
vida = Vida(100)

# evita que te quite vida 60 veces por segundo cuando estás tocando un meteoro
golpe_cooldown = 0  # frames

SPAWN_METEORO = pygame.USEREVENT + 1
pygame.time.set_timer(SPAWN_METEORO, 650)


def nivel_por_puntos(score):
    return min(8, 1 + score // 300)


def reset_partida():
    global puntos, jugador, meteoritos, estado, vida, golpe_cooldown
    puntos = 0
    jugador = Jugador()
    meteoritos = []
    vida = Vida(100)
    golpe_cooldown = 0
    estado = JUEGO


tick = 0
ejecutando = True

while ejecutando:
    dt = reloj.tick(60)
    tick += 1

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

        if evento.type == pygame.KEYDOWN:
            if estado == MENU and evento.key == pygame.K_SPACE:
                reset_partida()

            elif estado == GAMEOVER:
                if evento.key == pygame.K_r:
                    reset_partida()
                elif evento.key == pygame.K_ESCAPE:
                    estado = MENU

        if evento.type == SPAWN_METEORO and estado == JUEGO:
            meteoritos.append(Meteoro(nivel=nivel_por_puntos(puntos)))

    dibujar_fondo(pantalla, tick)

    if estado == MENU:
        texto_centrado(pantalla, "METEOR DODGE", fuente_titulo, BLANCO, 180)
        texto_centrado(pantalla, "ESPACIO: empezar", fuente_ui, AMARILLO, 290)
        texto_centrado(
            pantalla,
            "Flechas: moverte  |  Objetivo: sobrevivir",
            fuente_peq,
            BLANCO,
            340,
        )

    elif estado == JUEGO:
        keys = pygame.key.get_pressed()
        jugador.update(keys)

        puntos += max(1, dt // 16)

        for m in meteoritos:
            m.update()

        meteoritos = [m for m in meteoritos if not m.fuera()]

        golpe_cooldown = max(0, golpe_cooldown - 1)

        jrect = jugador.rect

        # ✅ colisión: quitar vida (NO gameover inmediato)
        for m in meteoritos[:]:  # copiamos para poder borrar sin romper el bucle
            if jrect.colliderect(m.rect) and golpe_cooldown == 0:
                vida.quitar_vida(10)
                golpe_cooldown = 30  # ~0.5s a 60fps

                # recomendado: quita el meteoro que te golpeó
                meteoritos.remove(m)

                if vida.mostrar() <= 0:
                    mejor = max(mejor, puntos)
                    estado = GAMEOVER
                break

        for m in meteoritos:
            m.draw(pantalla)

        jugador.draw(pantalla)

        # UI arriba: puntos + vida
        marcador = fuente_ui.render(
            f"Puntos: {puntos}   Mejor: {mejor}   Nivel: {nivel_por_puntos(puntos)}   Vida: {vida.mostrar()}",
            True,
            BLANCO,
        )
        pantalla.blit(marcador, (10, 10))

        # (opcional) indicador visual de “invulnerable” mientras cooldown > 0
        if golpe_cooldown > 0:
            aviso = fuente_peq.render("OUCH!", True, AMARILLO)
            pantalla.blit(aviso, (10, 45))

    elif estado == GAMEOVER:
        texto_centrado(pantalla, "GAME OVER", fuente_titulo, ROJO, 190)
        texto_centrado(
            pantalla,
            f"Puntuacion: {puntos}   Mejor: {mejor}",
            fuente_ui,
            BLANCO,
            280,
        )
        texto_centrado(
            pantalla,
            "R: reiniciar   ESC: menu",
            fuente_ui,
            AMARILLO,
            330,
        )

    pygame.display.flip()

pygame.quit()