from clases_base import Grafo

def Kruskal_I(grafo):
    """
    Algoritmo de Kruskal Inverso para encontrar el Árbol de Expansión Mínima (MST).
    """
    arbol_mst = Grafo(dirigido=False)
    
    # 1. Agregar nodos conservando sus coordenadas originales
    nodos_ids = []
    for id_nodo, nodo_obj in grafo.nodos.items():
        arbol_mst.agregar_nodo(id_nodo, x=nodo_obj.x, y=nodo_obj.y)
        nodos_ids.append(id_nodo)

    # 2. Extraer todas las aristas y ordenarlas de MAYOR a MENOR peso
    aristas_list = []
    for arista_obj in grafo.aristas.values():
        u_raw = getattr(arista_obj, 'origen', None)
        v_raw = getattr(arista_obj, 'destino', None)
        peso = getattr(arista_obj, 'peso', getattr(arista_obj, 'distancia', 1))

        if u_raw is not None and v_raw is not None:
            # Extracción de ID exacta a la que ya depuramos
            u = u_raw.id if hasattr(u_raw, 'id') else u_raw
            v = v_raw.id if hasattr(v_raw, 'id') else v_raw
            
            if str(u) < str(v): 
                aristas_list.append((u, v, peso))

    # Orden Inverso (reverse=True) para que los pesos más altos queden al principio
    aristas_list.sort(key=lambda x: x[2], reverse=True) 

    # Diccionario temporal para simular la eliminación de aristas sin afectar la clase base
    aristas_activas = {(u, v): peso for u, v, peso in aristas_list}

    # 3. Función auxiliar para verificar conectividad mediante BFS
    def es_conexo():
        if not nodos_ids:
            return True
        
        # Crear lista de adyacencia temporal
        adj = {n: [] for n in nodos_ids}
        for u, v in aristas_activas.keys():
            adj[u].append(v)
            adj[v].append(u)
            
        visitados = set()
        nodo_inicio = nodos_ids[0]
        cola = [nodo_inicio]
        visitados.add(nodo_inicio)
        
        while cola:
            actual = cola.pop(0)
            for vecino in adj[actual]:
                if vecino not in visitados:
                    visitados.add(vecino)
                    cola.append(vecino)
                    
        return len(visitados) == len(nodos_ids)

    # 4. Proceso de eliminación (Kruskal Inverso)
    for u, v, peso in aristas_list:
        # Quitamos la arista temporalmente
        del aristas_activas[(u, v)]
        
        # Si al quitarla el grafo se rompe en dos, la regresamos obligatoriamente
        if not es_conexo():
            aristas_activas[(u, v)] = peso

    # 5. Construir el árbol final utilizando el método que ya validamos
    peso_total_mst = 0
    for (u, v), peso in aristas_activas.items():
        arbol_mst.agregar_arista(u, v)
        peso_total_mst += peso

    print(f"MST calculado con Kruskal Inverso. Peso total: {peso_total_mst}")
    
    return arbol_mst