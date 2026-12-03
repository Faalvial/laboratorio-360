// x e y se miden en las panorámicas equirectangulares de 4096 × 2048.
export const IMAGE_WIDTH = 4096;
export const IMAGE_HEIGHT = 2048;
export const START = 'puerta';

export const stations = {
  puerta: {
    name: 'Puerta de entrada', image: 'puerta_entrada', home: [36, 1170],
    links: [{ to: 'refrigeradora', floor: [45, 1355] }],
  },
  refrigeradora: {
    name: 'Entrada y refrigeradora', image: 'entrada_refrigeradora', home: [2010, 1205],
    links: [
      { to: 'puerta', floor: [4090, 1460] },
      { to: 'centro', floor: [690, 1470] },
      { to: 'estufa', floor: [2070, 1430] },
    ],
  },
  centro: {
    name: 'Centro del laboratorio', image: 'centro_lab', home: [1930, 1210],
    links: [
      { to: 'refrigeradora', floor: [3940, 1470] },
      { to: 'columna', floor: [1930, 1455] },
      { to: 'campana', floor: [132, 1440] },
    ],
  },
  columna: {
    name: 'Columna', image: 'columna', home: [1030, 1215],
    links: [
      { to: 'centro', floor: [1030, 1465] },
      { to: 'almacen', floor: [2525, 1510] },
      { to: 'estufa', floor: [3570, 1490] },
    ],
  },
  campana: {
    name: 'Esquina de la campana', image: 'esquina_campana', home: [1920, 1130],
    links: [
      { to: 'centro', floor: [1015, 1445] },
      { to: 'almacen', floor: [3970, 1440] },
    ],
  },
  almacen: {
    name: 'Esquina del almacén', image: 'esquina_almacen', home: [1700, 1160],
    links: [
      { to: 'campana', floor: [785, 1480] },
      { to: 'columna', floor: [2850, 1505] },
    ],
  },
  estufa: {
    name: 'Esquina de la estufa', image: 'esquina_estufa', home: [3055, 1175],
    links: [
      { to: 'refrigeradora', floor: [3760, 1500] },
      { to: 'columna', floor: [1155, 1455] },
    ],
  },
};

// Estaciones que tienen además una panorámica de 8192 × 4096 en assets/panoramas_8k/.
// Se usan solo si la tarjeta gráfica admite texturas de ese tamaño.
export const PANORAMAS_8K = Object.keys(stations);

// Columna x hacia la que se mira al llegar a `to` desde `from`. Es la dirección
// opuesta a la flecha de regreso, así la cámara sigue el sentido del avance.
export function arrivalX(from, to) {
  const back = stations[to].links.find(link => link.to === from);
  if (!back) return stations[to].home[0];
  return (back.floor[0] + IMAGE_WIDTH / 2) % IMAGE_WIDTH;
}

export function yawAt(x) {
  return (x / IMAGE_WIDTH - 0.5) * Math.PI * 2;
}

export function pitchAt(y) {
  return (0.5 - y / IMAGE_HEIGHT) * Math.PI;
}

export function nearestAngle(current, target) {
  const delta = target - current;
  return current + Math.atan2(Math.sin(delta), Math.cos(delta));
}
