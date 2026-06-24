from clases_base import Grafo

def Kruskal_D(grafo):
    """
    Algoritmo de Kruskal Directo para encontrar el Árbol de Expansión Mínima (MST).
    """
    # 1. Inicializamos el árbol resultante (no dirigido para un MST)
    arbol_mst = Grafo(dirigido=False)
    
    # Agregamos todos los nodos originales al nuevo árbol conservando su posición (x, y)
    for id_nodo, nodo_obj in grafo.nodos.items():
        arbol_mst.agregar_nodo(id_nodo, x = nodo_obj.x, y = nodo_obj.y)

    # 2. Estructura Union-Find (Para detectar ciclos)
    padre = {nodo: nodo for nodo in grafo.nodos}
    rango = {nodo: 0 for nodo in grafo.nodos}

    def encontrar(nodo):
        # Compresión de ruta: hace que las búsquedas futuras sean ultra rápidas
        if padre[nodo] != nodo:
            padre[nodo] = encontrar(padre[nodo])
        return padre[nodo]

    def unir(nodo1, nodo2):
        raiz1 = encontrar(nodo1)
        raiz2 = encontrar(nodo2)
        
        # Si tienen diferente raíz, unirlos no forma ciclo
        if raiz1 != raiz2:
            if rango[raiz1] > rango[raiz2]:
                padre[raiz2] = raiz1
            elif rango[raiz1] < rango[raiz2]:
                padre[raiz1] = raiz2
            else:
                padre[raiz2] = raiz1
                rango[raiz1] += 1
            return True
        return False

    # 3. Extraer y ordenar todas las aristas por peso
    aristas_con_peso = []
    
    # Usamos .values() para extraer directamente los objetos Arista
    for arista_obj in grafo.aristas.values():
        
        # Extraemos lo que sea que esté en origen/destino (puede ser el ID o el objeto completo)
        u_raw = getattr(arista_obj, 'origen', None)
        v_raw = getattr(arista_obj, 'destino', None)
        peso = getattr(arista_obj, 'peso', getattr(arista_obj, 'distancia', 1))

        if u_raw is not None and v_raw is not None:
            # La magia: Si es un objeto Nodo, sacamos su ID. Si ya era un ID, lo dejamos intacto.
            u = u_raw.id if hasattr(u_raw, 'id') else u_raw
            v = v_raw.id if hasattr(v_raw, 'id') else v_raw

            # Como el grafo original no es dirigido, evitamos duplicar aristas
            if str(u) < str(v): 
                aristas_con_peso.append((u, v, peso))
                
    # Ordenamos la lista basándonos en el peso (que está en el índice 2 de la tupla)
    aristas_con_peso.sort(key = lambda x: x[2])        

    # 4. Construir el MST
    peso_total_mst = 0
    for u, v, peso in aristas_con_peso:
        if unir(u, v):  # Si unirlos no forma un ciclo
            arbol_mst.agregar_arista(u, v)
            peso_total_mst += peso

    # Opcional: Imprimir el peso total para tus capturas de pantalla del entregable
    print(f"MST calculado con Kruskal Directo. Peso total: {peso_total_mst}")
    
    return arbol_mst