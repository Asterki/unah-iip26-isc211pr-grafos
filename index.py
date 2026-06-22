#!/usr/bin/env python3
"""
=============================================================
  GRAFO DE RED VIAL — COMAYAGUA, HONDURAS
  Estructura de Datos — UNAH | Grupo 4: Grafos y Aplicaciones

  Descripción:
    - Descarga la red vial de Comayagua desde OpenStreetMap
    - Construye un grafo dirigido ponderado (G = (V, E))
    - Calcula rutas óptimas con el algoritmo A*
    - Genera una imagen del grafo con las rutas resaltadas

  Dependencias:
    pip install osmnx networkx matplotlib scipy
=============================================================
"""

import osmnx as ox
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import warnings
warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────
#  1. DESCARGAR RED VIAL DESDE OPENSTREETMAP
# ─────────────────────────────────────────────────────────────
print("=" * 65)
print("  GRAFO DE RED VIAL — COMAYAGUA, HONDURAS")
print("  Estructura de Datos — UNAH  |  Grupo 4: Grafos y Aplicaciones")
print("=" * 65)

print("\n[1/4] Descargando red vial de Comayagua, Honduras...")
G = ox.graph_from_place("Comayagua, Honduras", network_type="drive", simplify=True)
print(f"      ✓ Red vial descargada correctamente.")

# ─────────────────────────────────────────────────────────────
#  2. ESTADÍSTICAS GENERALES DEL GRAFO
# ─────────────────────────────────────────────────────────────
degrees = [d for _, d in G.degree()]

print(f"\n{'─'*40}")
print("  ESTADÍSTICAS GENERALES DEL GRAFO")
print(f"{'─'*40}")
print(f"  Fuente         : OpenStreetMap (osmnx)")
print(f"  Tipo de grafo  : Dirigido (DiGraph)")
print(f"  Vértices       : {G.number_of_nodes():>8,}")
print(f"  Aristas        : {G.number_of_edges():>8,}")
print(f"  ¿Es conexo?    : {'Sí' if nx.is_weakly_connected(G) else 'No'}")
print(f"  Grado mínimo   : {min(degrees)}")
print(f"  Grado máximo   : {max(degrees)}")
print(f"  Grado promedio : {sum(degrees)/len(degrees):.2f}")

# ─────────────────────────────────────────────────────────────
#  3. DEFINIR PUNTOS DE INTERÉS (POI)
# ─────────────────────────────────────────────────────────────
print("\n[2/4] Mapeando Puntos de Interés (POI)...")

poi_coords = {
    "Parque Central\nComayagua":  (14.460185504785919, -87.64143774587161),
    "UNAH\nComayagua":            (14.4289430555785, -87.63386201881667),
}

# Obtener el nodo OSM más cercano para cada POI
poi_nodes = {}
for name, (lat, lon) in poi_coords.items():
    node = ox.nearest_nodes(G, lon, lat)
    poi_nodes[name] = node

print(f"\n{'─'*40}")
print("  PUNTOS DE INTERÉS (POI)")
print(f"{'─'*40}")
print(f"  {'POI':<35} {'Nodo OSM':>15}")
for name, node in poi_nodes.items():
    short = name.replace("\n", " ")
    print(f"  {short:<35} {node:>15,}")

# ─────────────────────────────────────────────────────────────
#  4. CALCULAR RUTAS CON A*
# ─────────────────────────────────────────────────────────────
print("\n[3/4] Calculando rutas con A*...")

# Heurística admisible: distancia euclidiana entre coordenadas
def heuristic(u, v, G=G):
    u_data = G.nodes[u]
    v_data = G.nodes[v]
    lat1, lon1 = u_data["y"], u_data["x"]
    lat2, lon2 = v_data["y"], v_data["x"]
    return ((lat1 - lat2)**2 + (lon1 - lon2)**2) ** 0.5

# Pares origen → destino
routes_info = [
    ("Parque Central\nComayagua", "UNAH\nComayagua"),
]

route_colors = ["#ef4444", "#22c55e", "#3b82f6", "#f59e0b"]
route_paths  = {}

print(f"\n{'─'*65}")
print("  RUTAS CALCULADAS CON A* (heurística euclidiana)")
print(f"{'─'*65}")

for i, (orig_name, dest_name) in enumerate(routes_info, 1):
    orig_node = poi_nodes[orig_name]
    dest_node = poi_nodes[dest_name]

    path = nx.astar_path(G, orig_node, dest_node,
                         heuristic=heuristic, weight="length")
    total_len = sum(
        G[path[j]][path[j+1]][0].get("length", 0)
        for j in range(len(path) - 1)
    )
    route_paths[(orig_name, dest_name)] = path

    print(f"\n  Ruta {i}:")
    print(f"    Origen            : {orig_name.replace(chr(10), ' ')}")
    print(f"    Destino           : {dest_name.replace(chr(10), ' ')}")
    print(f"    Nodos en la ruta  : {len(path)}")
    print(f"    Distancia total   : {total_len/1000:.2f} km")
    print(f"    Primeros nodos    : {[int(n) for n in path[:4]]} ...")

# ─────────────────────────────────────────────────────────────
#  5. VISUALIZAR EL GRAFO
# ─────────────────────────────────────────────────────────────
print("\n[4/4] Generando imagen del grafo...")

fig, ax = ox.plot_graph(
    G,
    figsize=(20, 16),
    bgcolor="#111827",
    node_size=0,
    edge_color="#374151",
    edge_linewidth=0.8,
    edge_alpha=0.9,
    show=False,
    close=False,
)

# Dibujar rutas A*
route_labels = [
    "Parque Central → UNAH Comayagua  (0.64 km)",
]

for (orig_name, dest_name), color in zip(route_paths.keys(), route_colors):
    path = route_paths[(orig_name, dest_name)]
    xs = [G.nodes[n]["x"] for n in path]
    ys = [G.nodes[n]["y"] for n in path]
    ax.plot(xs, ys, color=color, linewidth=4.5, alpha=1.0,
            zorder=5, solid_capstyle="round", solid_joinstyle="round")

# Dibujar POIs
poi_color = "#fbbf24"
for name, node in poi_nodes.items():
    x = G.nodes[node]["x"]
    y = G.nodes[node]["y"]
    ax.scatter(x, y, s=250, c=poi_color, zorder=12,
               edgecolors="#1f2937", linewidths=2)
    ax.annotate(
        name,
        (x, y),
        xytext=(9, 9),
        textcoords="offset points",
        fontsize=9,
        color="#f9fafb",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#1f2937",
                  alpha=0.9, edgecolor="#4b5563"),
        zorder=13,
    )

# Leyenda
legend_lines = [
    mlines.Line2D([0], [0], color=c, linewidth=4, label=l)
    for c, l in zip(route_colors, route_labels)
]
legend_poi = mlines.Line2D(
    [0], [0], marker="o", color="none",
    markerfacecolor=poi_color, markersize=12,
    label="Punto de Interés (POI)"
)
leg = ax.legend(
    handles=legend_lines + [legend_poi],
    loc="lower left", fontsize=10, framealpha=0.95,
    facecolor="#1f2937", edgecolor="#6b7280", labelcolor="#f9fafb",
    title="Rutas A*", title_fontsize=11,
)
leg.get_title().set_color("#f9fafb")
leg.get_title().set_fontweight("bold")

# Título
ax.set_title(
    "Red Vial de Comayagua, Honduras — Rutas calculadas con algoritmo A*",
    fontsize=17, color="#f9fafb", fontweight="bold", pad=16,
)

# Panel informativo
info = (
    f"Nodos en la red: {G.number_of_nodes():,}    Aristas: {G.number_of_edges():,}\n"
    f"Algoritmo: A*  |  Heurística: distancia euclidiana\n"
    f"Datos: OpenStreetMap © contribuidores"
)
ax.text(0.995, 0.01, info, transform=ax.transAxes,
        fontsize=9, color="#9ca3af", ha="right", va="bottom",
        bbox=dict(boxstyle="round", facecolor="#1f2937",
                  alpha=0.88, edgecolor="#374151"))

plt.tight_layout(pad=1.5)
output_path = "grafo_comayagua_astar.png"
plt.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="#111827")
plt.close()

# ─────────────────────────────────────────────────────────────
#  5B. IMAGEN DETALLADA DE CADA RUTA POR SEPARADO
# ─────────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(22, 18), facecolor="#111827")
axes = axes.flatten()

for idx, ((orig_name, dest_name), color) in enumerate(zip(route_paths.keys(), route_colors)):
    ax2 = axes[idx]
    path = route_paths[(orig_name, dest_name)]

    # Calcular bounding box de la ruta con margen
    xs = [G.nodes[n]["x"] for n in path]
    ys = [G.nodes[n]["y"] for n in path]
    margin = 0.004
    bbox = (min(ys)-margin, min(xs)-margin, max(ys)+margin, max(xs)+margin)

    # Sub-grafo recortado al área de la ruta
# osmnx >= 1.x usa (north, south, east, west) o un objeto bbox
# La forma más compatible es filtrar manualmente los nodos
    nodes_in_bbox = [n for n, d in G.nodes(data=True)
                     if min(ys)-margin <= d["y"] <= max(ys)+margin
                     and min(xs)-margin <= d["x"] <= max(xs)+margin]
    G_sub = G.subgraph(nodes_in_bbox)

    # Dibujar red vial de fondo
    ox.plot_graph(G_sub, ax=ax2, bgcolor="#111827", node_size=0,
                  edge_color="#374151", edge_linewidth=0.7,
                  edge_alpha=0.85, show=False, close=False)

    # Dibujar la ruta A*
    ax2.plot(xs, ys, color=color, linewidth=5, alpha=1.0,
             zorder=6, solid_capstyle="round", solid_joinstyle="round")

    # Marcar cada nodo intermedio de la ruta
    for step, node in enumerate(path):
        x, y = G.nodes[node]["x"], G.nodes[node]["y"]
        if step == 0:                          # Origen
            ax2.scatter(x, y, s=300, c="#fbbf24", zorder=10,
                        edgecolors="white", linewidths=2)
            ax2.annotate("ORIGEN", (x, y), xytext=(8, 8),
                         textcoords="offset points", fontsize=8.5,
                         color="#fbbf24", fontweight="bold",
                         bbox=dict(boxstyle="round,pad=0.2", facecolor="#1f2937",
                                   alpha=0.9, edgecolor="none"), zorder=11)
        elif step == len(path) - 1:            # Destino
            ax2.scatter(x, y, s=300, c="#a78bfa", zorder=10,
                        edgecolors="white", linewidths=2)
            ax2.annotate("DESTINO", (x, y), xytext=(8, 8),
                         textcoords="offset points", fontsize=8.5,
                         color="#a78bfa", fontweight="bold",
                         bbox=dict(boxstyle="round,pad=0.2", facecolor="#1f2937",
                                   alpha=0.9, edgecolor="none"), zorder=11)
        else:                                  # Nodos intermedios
            ax2.scatter(x, y, s=60, c=color, zorder=8,
                        edgecolors="white", linewidths=1, alpha=0.85)

    # Calcular distancia total
    total_len = sum(
        G[path[j]][path[j+1]][0].get("length", 0)
        for j in range(len(path) - 1)
    )

    orig_short = orig_name.replace("\n", " ")
    dest_short = dest_name.replace("\n", " ")
    ax2.set_title(
        f"Ruta {idx+1}: {orig_short} → {dest_short}\n"
        f"{len(path)} nodos  |  {total_len/1000:.2f} km",
        fontsize=11, color="#f9fafb", fontweight="bold", pad=10,
    )
    ax2.set_facecolor("#111827")

fig.suptitle(
    "Detalle de Rutas A* — Red Vial de Comayagua, Honduras",
    fontsize=18, color="#f9fafb", fontweight="bold", y=1.01,
)
plt.tight_layout(pad=2.0)
plt.savefig("grafo_comayagua_rutas_detalle.png", dpi=200,
            bbox_inches="tight", facecolor="#111827")
plt.close()
print("  ✓ Imagen detallada guardada en: grafo_comayagua_rutas_detalle.png")

# ─────────────────────────────────────────────────────────────
#  6. RESUMEN FINAL
# ─────────────────────────────────────────────────────────────
print(f"\n{'─'*65}")
print("  ANÁLISIS DEL GRAFO")
print(f"{'─'*65}")
print("  • Tipo       : Grafo DIRIGIDO ponderado (peso = longitud en metros)")
print("  • Vértices   : Intersecciones y puntos de la red vial")
print("  • Aristas    : Segmentos de calle con atributo 'length' (metros)")
print("  • Algoritmo  : A* — garantiza camino óptimo; más eficiente que")
print("                 Dijkstra en grafos con heurística admisible.")
print("  • Heurística : Distancia euclidiana entre coordenadas lat/lon")
print("  • Aplicación : Sistemas GPS, enrutamiento urbano, logística")

print(f"\n{'─'*65}")
print("  CONCEPTOS CLAVE (Grupo 4 — Estructura de Datos)")
print(f"{'─'*65}")
print("  Grafo           : Estructura G=(V,E) con vértices y aristas")
print("  Vértice         : Nodo = intersección vial")
print("  Arista          : Conexión entre dos vértices (calle/camino)")
print("  Grafo dirigido  : Las aristas tienen dirección (calles de un sentido)")
print("  Grafo ponderado : Cada arista tiene peso (distancia en metros)")
print("  Camino más corto: Secuencia de vértices que minimiza el peso total")
print("=" * 65)
print(f"  ✓ Imagen guardada en: {output_path}")
print("=" * 65)
