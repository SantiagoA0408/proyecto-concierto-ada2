def generar_codigo_minizinc(n: int, m: int, ciudades: list) -> str:
    # 1. Preparar las listas en formato de arreglo MiniZinc
    # Para los nombres, escapamos comillas si existieran por seguridad
    lista_nombres = [f'"{c["nombre"].replace(chr(34), "")}"' for c in ciudades]
    lista_x = [str(c["x"]) for c in ciudades]
    lista_y = [str(c["y"]) for c in ciudades]

    # Convertir a cadenas con formato de arreglo MiniZinc: [item1, item2, ...]
    str_nombres = "[" + ", ".join(lista_nombres) + "]"
    str_x = "[" + ", ".join(lista_x) + "]"
    str_y = "[" + ", ".join(lista_y) + "]"

    # 2. Construir el archivo de MiniZinc con todas sus secciones comentadas
    codigo_mzn = f"""% ==============================================================================

% ------------------------------------------------------------------------------
% 1. PARAMETROS DEL MODELO
% ------------------------------------------------------------------------------
int: N = {n};  % Tamano del lado del cuadrado que representa el departamento
int: M = {m};  % Cantidad total de ciudades

% Arreglos que almacenan la informacion de cada una de las ciudades:
array[1..M] of string: nombres = {str_nombres};
array[1..M] of int: pos_x = {str_x};
array[1..M] of int: pos_y = {str_y};

% ------------------------------------------------------------------------------
% 2. VARIABLES DE DECISION
% ------------------------------------------------------------------------------
% Coordenadas del concierto dentro de los limites del plano [0, N]:
var 0..N: cx;  % Coordenada X del concierto
var 0..N: cy;  % Coordenada Y del concierto

% Arreglo con la distancia Manhattan desde el concierto hacia cada ciudad.
% La distancia Manhattan maxima posible en un plano N x N es 2 * N:
array[1..M] of var 0..2*N: dist;

% Variables auxiliares para medir la equidad y cercania:
var 0..2*N: max_dist;    % Distancia a la ciudad mas lejana (peor caso)
var 0..2*N: min_dist;    % Distancia a la ciudad mas cercana (mejor caso)
var 0..2*N: diferencia;  % Brecha de equidad entre extremos (max_dist - min_dist)

% ------------------------------------------------------------------------------
% 3. RESTRICCIONES DEL MODELO
% ------------------------------------------------------------------------------

% Restriccion 1: El concierto NO puede quedar directamente sobre ninguna ciudad.
% Para cada ciudad 'i', la coordenada (cx, cy) no puede ser igual a (pos_x[i], pos_y[i]).
constraint forall(i in 1..M)(
    cx != pos_x[i] \\/ cy != pos_y[i]
);

% Restriccion 2: Calculo de la distancia Manhattan a cada ciudad 'i':
% dist[i] = |cx - pos_x[i]| + |cy - pos_y[i]|
constraint forall(i in 1..M)(
    dist[i] = abs(cx - pos_x[i]) + abs(cy - pos_y[i])
);

% Restriccion 3: Determinacion de las distancias extremas y la brecha de equidad:
constraint max_dist = max(dist);
constraint min_dist = min(dist);
constraint diferencia = max_dist - min_dist;

% ------------------------------------------------------------------------------
% 4. FUNCION OBJETIVO
% ------------------------------------------------------------------------------
var int: funcion_objetivo = max_dist + diferencia;

solve minimize funcion_objetivo;

% ------------------------------------------------------------------------------
% 5. SALIDA FORMATEADA
% ------------------------------------------------------------------------------
output [
    "==========================================================\\n",
    "       RESULTADO OPTIMO: UBICACION DEL CONCIERTO          \\n",
    "==========================================================\\n",
    "Ubicacion del Concierto: (X = ", show(cx), ", Y = ", show(cy), ")\\n\\n",
    "Distancias Manhattan a cada ciudad:\\n",
    concat([ "  * " ++ nombres[i] ++ " (" ++ show(pos_x[i]) ++ ", " ++ show(pos_y[i]) ++ "): " ++ show(dist[i]) ++ " km\\n" | i in 1..M ]),
    "\\nMetricas de Optimizacion:\\n",
    "  - Distancia a la ciudad mas cercana (min_dist): ", show(min_dist), " km\\n",
    "  - Distancia a la ciudad mas lejana (max_dist):  ", show(max_dist), " km\\n",
    "  - Brecha de equidad (max_dist - min_dist):      ", show(diferencia), " km\\n",
    "  - Valor de la funcion objetivo:                 ", show(funcion_objetivo), "\\n",
    "==========================================================\\n"
];
"""
    return codigo_mzn
