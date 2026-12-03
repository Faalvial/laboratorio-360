// Plano esquemático del laboratorio (metros aproximados; x hacia el este, y hacia el sur).
// El norte es el muro de ventanas. Las posiciones se dibujaron a partir de las panorámicas.
const PLANO = {
  ancho: 12,
  alto: 11.2,
  sala: { x: 0, y: 0, w: 12, h: 8 },
  puertaX: [10.4, 11.6],
  bancos: [
    { x: 3.6, y: 3.2, w: 1.0, h: 3.4 },
    { x: 7.4, y: 3.2, w: 1.0, h: 3.4 },
  ],
};

// Orientación de cada panorámica: grados que hay que sumar al ángulo de la cámara para
// obtener el rumbo en el plano. Se midió con el muro de ventanas (norte) de cada foto.
export const ORIENTACION = {
  puerta: 176.8,
  refrigeradora: 0,
  centro: 9,
  columna: -86.5,
  campana: -167,
  almacen: -61,
  estufa: 5.4,
};

const POSICION = {
  puerta: [11, 9.5],
  refrigeradora: [10.3, 5.8],
  estufa: [10, 2],
  columna: [6.2, 2],
  centro: [6, 4.6],
  almacen: [2, 2.4],
  campana: [3.4, 6.8],
};

const SVG = 'http://www.w3.org/2000/svg';
function svg(tag, attrs = {}) {
  const el = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
  return el;
}

export class Minimapa {
  constructor(contenedor, stations, alViajar) {
    this.contenedor = contenedor;
    this.stations = stations;
    this.botones = new Map();
    const escala = 100 / PLANO.ancho;
    this.escala = escala;

    const lienzo = document.createElement('div');
    lienzo.className = 'minimapa-plano';
    contenedor.querySelector('.minimapa-lienzo').append(lienzo);
    const dibujo = svg('svg', {
      viewBox: `0 0 ${PLANO.ancho * escala} ${PLANO.alto * escala}`,
      'aria-hidden': 'true',
      focusable: 'false',
    });
    const { sala } = PLANO;
    dibujo.append(
      svg('rect', {
        class: 'mm-sala', x: sala.x * escala + 1, y: sala.y * escala + 1,
        width: sala.w * escala - 2, height: sala.h * escala - 2, rx: 2,
      }),
      svg('line', {
        class: 'mm-ventanas', x1: 1.2 * escala, y1: 1, x2: (sala.w - 0.4) * escala, y2: 1,
      }),
      svg('line', {
        class: 'mm-puerta', x1: PLANO.puertaX[0] * escala, y1: sala.h * escala - 1,
        x2: PLANO.puertaX[1] * escala, y2: sala.h * escala - 1,
      }),
    );
    for (const banco of PLANO.bancos) {
      dibujo.append(svg('rect', {
        class: 'mm-banco', x: banco.x * escala, y: banco.y * escala,
        width: banco.w * escala, height: banco.h * escala, rx: 1.5,
      }));
    }
    // Caminos entre estaciones (cada par una sola vez).
    const vistos = new Set();
    for (const [id, estacion] of Object.entries(stations)) {
      for (const enlace of estacion.links) {
        const clave = [id, enlace.to].sort().join('|');
        if (vistos.has(clave)) continue;
        vistos.add(clave);
        const [x1, y1] = POSICION[id];
        const [x2, y2] = POSICION[enlace.to];
        dibujo.append(svg('line', {
          class: 'mm-camino', x1: x1 * escala, y1: y1 * escala, x2: x2 * escala, y2: y2 * escala,
        }));
      }
    }
    this.cono = svg('path', { class: 'mm-cono', d: this.trazoCono(55) });
    this.conoGrupo = svg('g');
    this.conoGrupo.append(this.cono);
    dibujo.append(this.conoGrupo);
    lienzo.append(dibujo);

    for (const [id, estacion] of Object.entries(stations)) {
      const [x, y] = POSICION[id];
      const boton = document.createElement('button');
      boton.type = 'button';
      boton.className = 'mm-estacion';
      boton.style.left = (x / PLANO.ancho * 100) + '%';
      boton.style.top = (y / PLANO.alto * 100) + '%';
      boton.setAttribute('aria-label', 'Ir a ' + estacion.name);
      boton.title = estacion.name;
      boton.addEventListener('click', () => alViajar(id));
      lienzo.append(boton);
      this.botones.set(id, boton);
    }
  }

  trazoCono(grados) {
    const r = 1.7 * this.escala;
    const a = (grados / 2) * Math.PI / 180;
    return `M0 0 L${Math.sin(-a) * r} ${-Math.cos(a) * r} A${r} ${r} 0 0 1 ${Math.sin(a) * r} ${-Math.cos(a) * r} Z`;
  }

  // rumboCamara: ángulo de la cámara en radianes dentro de la panorámica (sin desplazamiento).
  actualizar(id, rumboCamara, fovHorizontal) {
    for (const [estacion, boton] of this.botones) {
      if (estacion === id) boton.setAttribute('aria-current', 'location');
      else boton.removeAttribute('aria-current');
    }
    const [x, y] = POSICION[id];
    const grados = rumboCamara * 180 / Math.PI + ORIENTACION[id];
    if (fovHorizontal && Math.abs(fovHorizontal - (this.fov ?? 0)) > 1) {
      this.fov = fovHorizontal;
      this.cono.setAttribute('d', this.trazoCono(Math.min(fovHorizontal, 120)));
    }
    this.conoGrupo.setAttribute(
      'transform', `translate(${x * this.escala} ${y * this.escala}) rotate(${grados.toFixed(1)})`,
    );
  }
}
