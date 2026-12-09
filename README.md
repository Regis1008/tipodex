# Tipodex

Pokédex personal en español, instalable en Android como app web (PWA) y usable sin conexión.

- **Tipos:** tabla completa y calculadora de debilidades para uno o dos tipos.
- **Pokémon:** lista con búsqueda, filtro por tipo, orden por estadísticas y ficha con habilidades y debilidades.
- **Movimientos:** filtro por tipo y categoría, orden por poder, precisión, PP o prioridad.
- **Naturalezas:** tabla 5×5 de qué sube y qué baja, con filtros y sabores favoritos.
- **Grupos Huevo:** los 15 grupos con sus Pokémon, y en cada ficha el grupo, los ciclos de eclosión y el reparto de sexos.
- **Entrenadores:** combates importantes de cada juego original (líderes, rivales, villanos, Alto Mando y Campeón) en orden de aparición, con número de Pokémon, niveles, movimientos, objetos y habilidades. Pensado para Nuzlocke. Elige tu inicial para ver el equipo correcto del rival y, en Negro 2 / Blanco 2, el Modo Desafío. Datos de [nuzlocke.app](https://github.com/domtronn/nuzlocke.app) (BSD-3).
- **Mapas:** mapas de las 10 regiones con zoom (pellizcar, doble toque o botones) y lista de lugares con los Pokémon salvajes de cada uno. Las imágenes de los mapas se cargan desde WikiDex y Pokémon Wiki (Fandom); no se guardan en este repositorio.

## Instalar en Android
Abre la web de GitHub Pages en Chrome → menú ⋮ → **Añadir a pantalla de inicio** (o **Instalar app**).

## Actualizar los datos
```
git clone --depth 1 https://github.com/PokeAPI/pokeapi /tmp/pokeapi
python3 tools/build_data.py /tmp/pokeapi/data/v2/csv data.json
python3 tools/build_maps.py /tmp/pokeapi/data/v2/csv maps.json
python3 tools/build_items.py /tmp/pokeapi/data/v2/csv items.json
python3 tools/build_dex.py /tmp/pokeapi/data/v2/csv .
git clone --depth 1 https://github.com/domtronn/nuzlocke.app /tmp/nuzlocke
python3 tools/build_trainers.py /tmp/nuzlocke/src/lib/data /tmp/pokeapi/data/v2/csv .
```
Después sube la versión en `sw.js` (`tipodex-v1` → `v2`) para que los móviles recojan los datos nuevos.

## Aviso
App no oficial hecha por fans, sin ánimo de lucro y sin relación con Nintendo, Game Freak, Creatures ni The Pokémon Company. Pokémon y sus nombres son marcas de sus respectivos dueños. Datos y sprites: [PokeAPI](https://pokeapi.co).
