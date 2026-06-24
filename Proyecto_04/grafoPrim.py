from clases_base import Grafo

def Prim(grafo):
    """
    Algoritmo de Prim para encontrar el Árbol de Expansión Mínima (MST).
    Implementación 100% desde cero, sin librerías externas.
    """
    arbol_mst = Grafo(dirigido=False)
    
    # 1. Copiamos todos los nodos conservando su posición geométrica
    nodos_ids = []
    for id_nodo, nodo_obj in grafo.nodos.items():
        arbol_mst.agregar_nodo(id_nodo, x=nodo_obj.x, y=nodo_obj.y)
        nodos_ids.append(id_nodo)

    if not nodos_ids:
        return arbol_mst

    # 2. Preparar diccionario de adyacencia
    adj = {n: [] for n in nodos_ids}

    # Llenamos la lista leyendo los objetos Arista con extracción segura
    for arista_obj in grafo.aristas.values():
        u_raw = getattr(arista_obj, 'origen', None)
        v_raw = getattr(arista_obj, 'destino', None)
        peso = getattr(arista_obj, 'peso', getattr(arista_obj, 'distancia', 1))

        if u_raw is not None and v_raw is not None:
            u = u_raw.id if hasattr(u_raw, 'id') else u_raw
            v = v_raw.id if hasattr(v_raw, 'id') else v_raw

            adj[u].append((peso, v, u, v))
            adj[v].append((peso, u, u, v))

    # 3. Estructuras de control para el ciclo
    visitados = set()
    aristas_disponibles = [] # Lista normal de Python
    
    nodo_inicio = nodos_ids[0]
    visitados.add(nodo_inicio)

    for arista in adj[nodo_inicio]:
        aristas_disponibles.append(arista)

    peso_total_mst = 0

    # FUNCIÓN MANUAL: Reemplaza a heapq para buscar el mínimo desde cero
    def extraer_minimo(lista_aristas):
        indice_min = 0
        for i in range(1, len(lista_aristas)):
            # Comparamos el peso (que está en la posición 0 de nuestra tupla)
            if lista_aristas[i][0] < lista_aristas[indice_min][0]:
                indice_min = i
        # Sacamos y devolvemos la arista ganadora
        return lista_aristas.pop(indice_min)

    # 4. Construir el MST iterativamente
    while aristas_disponibles and len(visitados) < len(nodos_ids):
        # Usamos nuestra propia función de extracción
        peso, vecino, u, v = extraer_minimo(aristas_disponibles)

        if vecino not in visitados:
            visitados.add(vecino)
            arbol_mst.agregar_arista(u, v) 
            peso_total_mst += peso

            for nueva_arista in adj[vecino]:
                _, nuevo_vecino, _, _ = nueva_arista
                if nuevo_vecino not in visitados:
                    aristas_disponibles.append(nueva_arista)

    print(f"MST calculado con Prim. Peso total: {peso_total_mst}")
    
    return arbol_mst