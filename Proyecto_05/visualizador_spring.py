import pygame
import math
import random
import cv2
import numpy as np

class VisualizadorSpring:
    def __init__(self, grafo, ancho=800, alto=800):
        self.grafo = grafo
        self.ancho = ancho
        self.alto = alto
        self.c1 = 2.0
        self.c2 = 30.0
        self.c3 = 10000.0
        self.delta = 0.1
        
        self.posiciones = {}
        for id_nodo in self.grafo.nodos.keys():
            self.posiciones[id_nodo] = [
                self.ancho / 2 + random.uniform(-50, 50),
                self.alto / 2 + random.uniform(-50, 50)
            ]
            
        self.aristas = []
        for arista_obj in self.grafo.aristas.values():
            u_raw = getattr(arista_obj, 'origen', None)
            v_raw = getattr(arista_obj, 'destino', None)
            if u_raw is not None and v_raw is not None:
                u = u_raw.id if hasattr(u_raw, 'id') else u_raw
                v = v_raw.id if hasattr(v_raw, 'id') else v_raw
                self.aristas.append((u, v))

    def calcular_fuerzas(self):
        desplazamientos = {n: [0.0, 0.0] for n in self.posiciones}
        nodos_ids = list(self.posiciones.keys())
        
        for i in range(len(nodos_ids)):
            u = nodos_ids[i]
            for j in range(i + 1, len(nodos_ids)):
                v = nodos_ids[j]
                dx = self.posiciones[u][0] - self.posiciones[v][0]
                dy = self.posiciones[u][1] - self.posiciones[v][1]
                distancia = math.sqrt(dx**2 + dy**2)
                
                if distancia < 0.1:
                    distancia = 0.1
                    dx = random.uniform(-0.1, 0.1)
                    dy = random.uniform(-0.1, 0.1)
                
                fuerza_rep = self.c3 / (distancia**2)
                fx = fuerza_rep * (dx / distancia)
                fy = fuerza_rep * (dy / distancia)
                
                desplazamientos[u][0] += fx
                desplazamientos[u][1] += fy
                desplazamientos[v][0] -= fx
                desplazamientos[v][1] -= fy

        for u, v in self.aristas:
            if u in self.posiciones and v in self.posiciones:
                dx = self.posiciones[v][0] - self.posiciones[u][0]
                dy = self.posiciones[v][1] - self.posiciones[u][1]
                distancia = math.sqrt(dx**2 + dy**2)
                if distancia < 0.1: distancia = 0.1
                    
                fuerza_attr = self.c1 * math.log(distancia / self.c2)
                fx = fuerza_attr * (dx / distancia)
                fy = fuerza_attr * (dy / distancia)
                
                desplazamientos[u][0] += fx
                desplazamientos[u][1] += fy
                desplazamientos[v][0] -= fx
                desplazamientos[v][1] -= fy

        for nodo in self.posiciones:
            self.posiciones[nodo][0] += desplazamientos[nodo][0] * self.delta
            self.posiciones[nodo][1] += desplazamientos[nodo][1] * self.delta
            self.posiciones[nodo][0] = max(20, min(self.ancho - 20, self.posiciones[nodo][0]))
            self.posiciones[nodo][1] = max(20, min(self.alto - 20, self.posiciones[nodo][1]))

    def renderizar(self, nombre_modelo="Grafo", segundos_grabacion=10):
        """
        Renderiza la animación y graba automáticamente un video .avi
        segundos_grabacion: Tiempo que durará la captura antes de auto-cerrarse.
        """
        pygame.init()
        pantalla = pygame.display.set_mode((self.ancho, self.alto))
        pygame.display.set_caption(f"Grabando {nombre_modelo} ({segundos_grabacion}s)...")
        reloj = pygame.time.Clock()

        # --- PREPARATIVOS DE OPENCV PARA EL VIDEO ---
        fps = 60
        frames_totales = fps * segundos_grabacion
        frames_actuales = 0
        
        # Usamos XVID que es sumamente compatible con reproductores de Windows
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        nombre_archivo = f"{nombre_modelo}.avi"
        video_out = cv2.VideoWriter(nombre_archivo, fourcc, fps, (self.ancho, self.alto))

        corriendo = True
        pausado = False
        
        while corriendo:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT: corriendo = False
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE: corriendo = False
                    elif evento.key == pygame.K_SPACE: pausado = not pausado

            if not pausado: self.calcular_fuerzas()

            pantalla.fill((20, 20, 25))

            for u, v in self.aristas:
                if u in self.posiciones and v in self.posiciones:
                    pygame.draw.line(pantalla, (100, 150, 200), self.posiciones[u], self.posiciones[v], 1)

            for nodo, (x, y) in self.posiciones.items():
                pygame.draw.circle(pantalla, (255, 100, 100), (int(x), int(y)), 5)

            pygame.display.flip()

            # --- CAPTURA DE PÍXELES Y ESCRITURA EN EL VIDEO ---
            # 1. Extraemos los píxeles de Pygame
            vista_pixeles = pygame.surfarray.array3d(pantalla)
            # 2. Rotamos la matriz porque Pygame usa (x,y) y OpenCV usa (y,x)
            frame = np.transpose(vista_pixeles, (1, 0, 2))
            # 3. Convertimos los colores de RGB a BGR (OpenCV lee invertido)
            frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            # 4. Guardamos el cuadro en el archivo
            video_out.write(frame_bgr)

            # Auto-cerrado al alcanzar el límite de tiempo
            frames_actuales += 1
            if frames_actuales >= frames_totales:
                corriendo = False

            reloj.tick(fps)

        # Liberamos la memoria del video y cerramos Pygame
        video_out.release()
        pygame.quit()
        print(f"      [✓] Video generado exitosamente: {nombre_archivo}")