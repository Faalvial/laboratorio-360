import * as THREE from '../vendor/three.module.min.js';
import { fotos, puntos } from './puntos.js';
import { yawAt, pitchAt } from './stations.js';

const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const ICONOS = {
  modelo: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.8 20 7.3v9.4l-8 4.5-8-4.5V7.3z"/><path d="M4 7.3l8 4.5 8-4.5M12 11.8v9.4"/></svg>',
  pictogramas: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.5 21.5 12 12 21.5 2.5 12z"/><path d="M12 8v5" stroke-linecap="round"/><circle cx="12" cy="16" r=".6" fill="currentColor"/></svg>',
  foto: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.2"/><path d="m15.2 15.2 5.3 5.3M10.5 7.8v5.4M7.8 10.5h5.4"/></svg>',
};

function fotoUrl(id) {
  return new URL('../assets/fotos/' + id + '.jpg', import.meta.url).href;
}

export function modeloUrl(archivo) {
  return new URL('../assets/modelos/' + archivo, import.meta.url).href;
}

let catalogo;
export function leerCatalogo() {
  catalogo ??= fetch(modeloUrl('objetos.json'))
    .then(response => {
      if (!response.ok) throw new Error('No se pudo leer objetos.json');
      return response.json();
    })
    .then(data => new Map(data.objetos.map(objeto => [objeto.id, objeto])));
  return catalogo;
}

/* ---------- Visor de fotos con acercamiento ---------- */

class VisorFotos {
  constructor() {
    this.dialog = document.querySelector('#visor-foto');
    this.marco = this.dialog.querySelector('.foto-marco');
    this.imagen = this.dialog.querySelector('.foto-marco img');
    this.titulo = this.dialog.querySelector('#visor-foto-titulo');
    this.texto = this.dialog.querySelector('.foto-texto');
    this.contador = this.dialog.querySelector('.foto-contador');
    this.anterior = this.dialog.querySelector('[data-accion="anterior"]');
    this.siguiente = this.dialog.querySelector('[data-accion="siguiente"]');
    this.nivel = this.dialog.querySelector('.foto-nivel');
    this.lista = [];
    this.indice = 0;
    this.escala = 1;
    this.x = 0;
    this.y = 0;
    this.arrastre = null;
    this.toques = new Map();

    this.dialog.querySelector('[data-accion="cerrar"]').addEventListener('click', () => this.dialog.close());
    this.dialog.querySelector('[data-accion="acercar"]').addEventListener('click', () => this.zoom(this.escala * 1.5));
    this.dialog.querySelector('[data-accion="alejar"]').addEventListener('click', () => this.zoom(this.escala / 1.5));
    this.dialog.querySelector('[data-accion="restablecer"]').addEventListener('click', () => this.zoom(1));
    this.anterior.addEventListener('click', () => this.mostrar(this.indice - 1));
    this.siguiente.addEventListener('click', () => this.mostrar(this.indice + 1));
    this.dialog.addEventListener('click', event => { if (event.target === this.dialog) this.dialog.close(); });
    this.dialog.addEventListener('keydown', event => this.teclado(event));
    this.marco.addEventListener('dblclick', event => this.zoom(this.escala > 1 ? 1 : 2.5, event));
    this.marco.addEventListener('wheel', event => {
      event.preventDefault();
      this.zoom(this.escala * (event.deltaY < 0 ? 1.2 : 1 / 1.2), event);
    }, { passive: false });
    this.marco.addEventListener('pointerdown', event => this.presionar(event));
    this.marco.addEventListener('pointermove', event => this.mover(event));
    for (const tipo of ['pointerup', 'pointercancel', 'lostpointercapture']) {
      this.marco.addEventListener(tipo, event => this.soltar(event));
    }
  }

  abrir(ids, inicio = 0) {
    this.lista = ids;
    this.mostrar(inicio);
    if (!this.dialog.open) this.dialog.showModal();
  }

  mostrar(indice) {
    if (indice < 0 || indice >= this.lista.length) return;
    this.indice = indice;
    const id = this.lista[indice];
    const datos = fotos[id] ?? { titulo: id, texto: '' };
    this.imagen.src = fotoUrl(id);
    this.imagen.alt = datos.titulo + '. ' + datos.texto;
    this.titulo.textContent = datos.titulo;
    this.texto.textContent = datos.texto;
    const varias = this.lista.length > 1;
    this.contador.hidden = !varias;
    this.contador.textContent = `Foto ${indice + 1} de ${this.lista.length}`;
    this.anterior.hidden = !varias;
    this.siguiente.hidden = !varias;
    this.anterior.disabled = indice === 0;
    this.siguiente.disabled = indice === this.lista.length - 1;
    this.zoom(1);
  }

  zoom(escala, event) {
    const nueva = THREE.MathUtils.clamp(escala, 1, 6);
    if (event && nueva !== this.escala) {
      // Acerca hacia el punto señalado.
      const caja = this.marco.getBoundingClientRect();
      const px = event.clientX - caja.left - caja.width / 2;
      const py = event.clientY - caja.top - caja.height / 2;
      const factor = nueva / this.escala;
      this.x = px - (px - this.x) * factor;
      this.y = py - (py - this.y) * factor;
    }
    this.escala = nueva;
    if (nueva === 1) {
      this.x = 0;
      this.y = 0;
    }
    this.aplicar();
  }

  aplicar() {
    const caja = this.marco.getBoundingClientRect();
    const limiteX = (caja.width * (this.escala - 1)) / 2;
    const limiteY = (caja.height * (this.escala - 1)) / 2;
    this.x = THREE.MathUtils.clamp(this.x, -limiteX, limiteX);
    this.y = THREE.MathUtils.clamp(this.y, -limiteY, limiteY);
    this.imagen.style.transform = `translate(${this.x}px, ${this.y}px) scale(${this.escala})`;
    this.marco.dataset.zoom = String(this.escala > 1);
    this.nivel.textContent = Math.round(this.escala * 100) + ' %';
  }

  presionar(event) {
    this.toques.set(event.pointerId, { x: event.clientX, y: event.clientY });
    this.marco.setPointerCapture(event.pointerId);
    if (this.toques.size === 2) {
      const [a, b] = [...this.toques.values()];
      this.pellizco = { distancia: Math.hypot(a.x - b.x, a.y - b.y), escala: this.escala };
      this.arrastre = null;
    } else {
      this.arrastre = { x: event.clientX, y: event.clientY, ox: this.x, oy: this.y };
    }
  }

  mover(event) {
    if (!this.toques.has(event.pointerId)) return;
    this.toques.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (this.toques.size === 2 && this.pellizco) {
      const [a, b] = [...this.toques.values()];
      const distancia = Math.hypot(a.x - b.x, a.y - b.y);
      this.zoom(this.pellizco.escala * distancia / this.pellizco.distancia);
      return;
    }
    if (!this.arrastre || this.escala === 1) return;
    this.x = this.arrastre.ox + event.clientX - this.arrastre.x;
    this.y = this.arrastre.oy + event.clientY - this.arrastre.y;
    this.aplicar();
  }

  soltar(event) {
    this.toques.delete(event.pointerId);
    if (this.toques.size < 2) this.pellizco = null;
    if (this.toques.size === 0) this.arrastre = null;
  }

  teclado(event) {
    const pasos = { ArrowLeft: [40, 0], ArrowRight: [-40, 0], ArrowUp: [0, 40], ArrowDown: [0, -40] };
    if (event.key === '+' || event.key === '=') this.zoom(this.escala * 1.5);
    else if (event.key === '-') this.zoom(this.escala / 1.5);
    else if (event.key === '0') this.zoom(1);
    else if (pasos[event.key] && this.escala > 1) {
      this.x += pasos[event.key][0];
      this.y += pasos[event.key][1];
      this.aplicar();
    } else if (event.key === 'PageUp') this.mostrar(this.indice - 1);
    else if (event.key === 'PageDown') this.mostrar(this.indice + 1);
    else return;
    event.preventDefault();
  }
}

/* ---------- Ficha con el modelo 3D ---------- */

class FichaModelo {
  constructor(visorFotos) {
    this.visorFotos = visorFotos;
    this.dialog = document.querySelector('#ficha');
    this.escenario = this.dialog.querySelector('.ficha-escenario');
    this.estado = this.dialog.querySelector('.ficha-estado');
    this.titulo = this.dialog.querySelector('#ficha-titulo');
    this.ubicacion = this.dialog.querySelector('.ficha-ubicacion');
    this.descripcion = this.dialog.querySelector('.ficha-descripcion');
    this.galeria = this.dialog.querySelector('.ficha-fotos');
    this.girar = this.dialog.querySelector('[data-accion="girar"]');
    this.modelos = new Map();
    this.peticion = 0;

    this.dialog.querySelector('[data-accion="cerrar"]').addEventListener('click', () => this.dialog.close());
    this.dialog.addEventListener('click', event => { if (event.target === this.dialog) this.dialog.close(); });
    this.dialog.addEventListener('close', () => this.detener());
    this.dialog.querySelector('[data-accion="centrar"]').addEventListener('click', () => this.encuadrar());
    this.girar.addEventListener('click', () => {
      if (!this.controles) return;
      this.controles.autoRotate = !this.controles.autoRotate;
      this.girar.setAttribute('aria-pressed', String(this.controles.autoRotate));
    });

    this.enSuLugar = this.dialog.querySelector('[data-accion="en-su-lugar"]');
    this.enSuLugar.addEventListener('click', () => {
      const punto = this.punto;
      const datos = this.datos;
      this.dialog.close();
      this.alVerEnSuLugar?.(punto, datos);
    });
  }

  async preparar() {
    if (this.renderer !== undefined) return this.renderer;
    const canvas = document.createElement('canvas');
    if (!canvas.getContext('webgl2')) {
      this.renderer = null;
      return null;
    }
    const [{ GLTFLoader }, { OrbitControls }] = await Promise.all([
      import('../vendor/addons/loaders/GLTFLoader.js'),
      import('../vendor/addons/controls/OrbitControls.js'),
    ]);
    this.loader = new GLTFLoader();
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    canvas.setAttribute('aria-hidden', 'true');
    this.escenario.prepend(canvas);

    this.escena = new THREE.Scene();
    this.escena.add(new THREE.HemisphereLight(0xfff8e8, 0x3b4238, 2.2));
    const sol = new THREE.DirectionalLight(0xffffff, 2.4);
    sol.position.set(2, 4, 3);
    const relleno = new THREE.DirectionalLight(0xdfe8ff, 0.9);
    relleno.position.set(-3, 1.5, -2);
    this.escena.add(sol, relleno);
    this.camara = new THREE.PerspectiveCamera(35, 1, 0.01, 50);
    this.controles = new OrbitControls(this.camara, canvas);
    this.controles.enableDamping = true;
    this.controles.autoRotateSpeed = 1.4;
    this.controles.addEventListener('change', () => this.dibujar());
    new ResizeObserver(() => this.ajustar()).observe(this.escenario);
    return this.renderer;
  }

  async abrir(punto) {
    const peticion = ++this.peticion;
    const datos = (await leerCatalogo()).get(punto.modelo);
    if (!datos) throw new Error('El modelo ' + punto.modelo + ' no está en objetos.json');
    this.punto = punto;
    this.datos = datos;
    this.enSuLugar.hidden = !punto.lugar || !this.alVerEnSuLugar;
    this.titulo.textContent = datos.nombre;
    this.ubicacion.textContent = `${datos.estacion} · ${datos.sector}`;
    this.descripcion.textContent = datos.descripcion;
    this.mostrarFotos(punto.fotos ?? []);
    this.estado.hidden = false;
    this.estado.textContent = 'Cargando modelo 3D…';
    this.estado.dataset.error = 'false';
    if (this.actual) this.escena.remove(this.actual);
    this.actual = null;
    if (!this.dialog.open) this.dialog.showModal();

    try {
      const renderer = await this.preparar();
      if (!renderer) {
        this.estado.textContent = 'Este navegador no puede mostrar el modelo 3D. Revisa las fotos de abajo.';
        return;
      }
      const modelo = await this.cargar(datos.archivo);
      if (peticion !== this.peticion || !this.dialog.open) return;
      this.actual = modelo;
      this.escena.add(modelo);
      this.cajaModelo = new THREE.Box3().setFromObject(modelo);
      this.estado.hidden = true;
      this.controles.autoRotate = !reducedMotion.matches;
      this.girar.setAttribute('aria-pressed', String(this.controles.autoRotate));
      this.ajustar();
      this.encuadrar();
      this.iniciar();
    } catch (error) {
      console.error(error);
      this.estado.textContent = 'No se pudo cargar el modelo 3D. Revisa las fotos de abajo.';
      this.estado.dataset.error = 'true';
    }
  }

  async cargar(archivo) {
    if (!this.modelos.has(archivo)) {
      this.modelos.set(archivo, this.loader.loadAsync(modeloUrl(archivo)).then(gltf => gltf.scene));
    }
    try {
      return await this.modelos.get(archivo);
    } catch (error) {
      this.modelos.delete(archivo);
      throw error;
    }
  }

  mostrarFotos(ids) {
    this.galeria.replaceChildren();
    this.galeria.hidden = ids.length === 0;
    ids.forEach((id, indice) => {
      const datos = fotos[id] ?? { titulo: id };
      const boton = document.createElement('button');
      boton.type = 'button';
      boton.className = 'ficha-foto';
      boton.setAttribute('aria-label', 'Ampliar foto: ' + datos.titulo);
      const img = document.createElement('img');
      img.src = fotoUrl(id);
      img.alt = '';
      img.loading = 'lazy';
      boton.append(img);
      boton.addEventListener('click', () => this.visorFotos.abrir(ids, indice));
      this.galeria.append(boton);
    });
  }

  encuadrar(direccion = new THREE.Vector3(0.55, 0.38, 1)) {
    if (!this.actual) return;
    const caja = this.cajaModelo;
    const centro = caja.getCenter(new THREE.Vector3());
    const radio = caja.getBoundingSphere(new THREE.Sphere()).radius;
    const distancia = radio / Math.sin(THREE.MathUtils.degToRad(this.camara.fov / 2)) * 1.08;
    this.camara.near = distancia / 100;
    this.camara.far = distancia * 10;
    this.camara.position.copy(centro).add(direccion.clone().normalize().multiplyScalar(distancia));
    this.camara.updateProjectionMatrix();
    this.controles.target.copy(centro);
    this.controles.minDistance = radio * 0.6;
    this.controles.maxDistance = distancia * 2.5;
    this.controles.update();
    this.dibujar();
  }

  ajustar() {
    if (!this.renderer) return;
    const { clientWidth, clientHeight } = this.escenario;
    if (!clientWidth || !clientHeight) return;
    this.camara.aspect = clientWidth / clientHeight;
    this.camara.updateProjectionMatrix();
    this.renderer.setSize(clientWidth, clientHeight, false);
    this.dibujar();
  }

  iniciar() {
    if (this.bucle) return;
    const paso = () => {
      this.bucle = requestAnimationFrame(paso);
      this.controles.update();
    };
    this.bucle = requestAnimationFrame(paso);
  }

  detener() {
    cancelAnimationFrame(this.bucle);
    this.bucle = null;
    this.peticion++;
  }

  dibujar() {
    if (!this.renderer) return;
    this.renderer.render(this.escena, this.camara);
  }
}

/* ---------- Pictogramas de peligro interactivos ---------- */

// Centros de cada pictograma en la foto pictogramas-sga.jpg (1280 × 960), en porcentaje.
const PICTOGRAMAS = [
  {
    codigo: 'GHS01', nombre: 'Explosivo', x: 16, y: 30,
    significado: 'Sustancias inestables que pueden explotar por calor, golpe, fricción o chispa.',
    ejemplos: 'Peróxidos orgánicos, picratos, nitroglicerina.',
    precaucion: 'Guardar lejos del calor y de golpes; usar solo las cantidades necesarias.',
  },
  {
    codigo: 'GHS02', nombre: 'Inflamable', x: 32, y: 30,
    significado: 'Se encienden con facilidad al contacto con una llama, una chispa o una superficie caliente.',
    ejemplos: 'Etanol, acetona, hexano, éter.',
    precaucion: 'Mantener lejos de mecheros y equipos calientes, con el envase cerrado y en un lugar ventilado.',
  },
  {
    codigo: 'GHS03', nombre: 'Comburente', x: 48, y: 30,
    significado: 'Aportan oxígeno y hacen que un fuego sea más intenso o que empiece con facilidad.',
    ejemplos: 'Permanganato de potasio, nitrato de amonio, peróxido de hidrógeno concentrado.',
    precaucion: 'No guardarlos junto a sustancias inflamables ni materia orgánica.',
  },
  {
    codigo: 'GHS04', nombre: 'Gas a presión', x: 64, y: 30,
    significado: 'Gases comprimidos o licuados: pueden estallar si se calientan; los criogénicos queman por frío.',
    ejemplos: 'Balones de CO₂, oxígeno o nitrógeno; nitrógeno líquido.',
    precaucion: 'Asegurar los balones a la pared, lejos del calor; usar guantes para criogénicos.',
  },
  {
    codigo: 'GHS05', nombre: 'Corrosivo', x: 79, y: 30,
    significado: 'Destruyen la piel y los ojos al contacto y atacan los metales.',
    ejemplos: 'Ácido sulfúrico, ácido clorhídrico, hidróxido de sodio.',
    precaucion: 'Usar guantes y lentes. Ante una salpicadura en los ojos, usar el lavaojos al menos 15 minutos.',
  },
  {
    codigo: 'GHS06', nombre: 'Toxicidad aguda (categorías 1 a 3)', x: 22, y: 54,
    significado: 'Pueden causar la muerte o una intoxicación grave en pequeñas cantidades, al tragarlas, tocarlas o inhalarlas.',
    ejemplos: 'Cianuros, metanol, sales de mercurio.',
    precaucion: 'Trabajar en la campana extractora y nunca pipetear con la boca.',
  },
  {
    codigo: 'GHS07', nombre: 'Nocivo o irritante (categoría 4)', x: 40, y: 54,
    significado: 'Irritan la piel, los ojos o las vías respiratorias, o son nocivos en dosis altas.',
    ejemplos: 'Muchos detergentes y soluciones diluidas de ácidos o bases.',
    precaucion: 'Evitar el contacto directo y lavarse las manos al terminar.',
  },
  {
    codigo: 'GHS08', nombre: 'Peligro grave para la salud', x: 57, y: 54,
    significado: 'Pueden causar cáncer, alterar el material genético, afectar la reproducción o dañar órganos con la exposición.',
    ejemplos: 'Benceno, formaldehído, dicromato de potasio.',
    precaucion: 'Usar la campana extractora y el equipo de protección completo.',
  },
  {
    codigo: 'GHS09', nombre: 'Peligro para el medio ambiente acuático', x: 75, y: 54,
    significado: 'Tóxicos para peces y otros organismos acuáticos.',
    ejemplos: 'Sulfato de cobre, sales de plata y de mercurio.',
    precaucion: 'No verterlos al lavadero: van a los recipientes de residuos rotulados.',
  },
];

class VisorPictogramas {
  constructor() {
    this.dialog = document.querySelector('#pictogramas');
    this.marco = this.dialog.querySelector('.picto-marco');
    this.info = this.dialog.querySelector('.picto-info');
    this.dialog.querySelector('[data-accion="cerrar"]').addEventListener('click', () => this.dialog.close());
    this.dialog.addEventListener('click', event => { if (event.target === this.dialog) this.dialog.close(); });
    this.botones = PICTOGRAMAS.map((p, i) => {
      const boton = document.createElement('button');
      boton.type = 'button';
      boton.className = 'picto-zona';
      boton.style.left = p.x + '%';
      boton.style.top = p.y + '%';
      boton.setAttribute('aria-label', `${p.codigo}: ${p.nombre}`);
      boton.addEventListener('click', () => this.elegir(i));
      this.marco.append(boton);
      return boton;
    });
  }

  abrir() {
    this.elegir(null);
    this.dialog.showModal();
  }

  elegir(indice) {
    this.botones.forEach((b, i) => b.setAttribute('aria-pressed', String(i === indice)));
    if (indice === null) {
      this.info.innerHTML = '<p class="picto-ayuda">Toca un pictograma para saber qué significa.</p>';
      return;
    }
    const p = PICTOGRAMAS[indice];
    this.info.replaceChildren();
    const codigo = document.createElement('p');
    codigo.className = 'ficha-ubicacion';
    codigo.textContent = p.codigo;
    const titulo = document.createElement('h3');
    titulo.textContent = p.nombre;
    const lista = document.createElement('dl');
    for (const [etiqueta, texto] of [['Qué indica', p.significado], ['Ejemplos', p.ejemplos], ['Cómo actuar', p.precaucion]]) {
      const dt = document.createElement('dt');
      dt.textContent = etiqueta;
      const dd = document.createElement('dd');
      dd.textContent = texto;
      lista.append(dt, dd);
    }
    this.info.append(codigo, titulo, lista);
  }
}

/* ---------- Botones sobre la panorámica ---------- */

export class PuntosDeInteres {
  // opciones: alAbrir(), verEnSuLugar(punto, datos)
  constructor(contenedor, opciones = {}) {
    this.contenedor = contenedor;
    this.opciones = opciones;
    this.visorFotos = new VisorFotos();
    this.ficha = new FichaModelo(this.visorFotos);
    this.ficha.alVerEnSuLugar = opciones.verEnSuLugar;
    this.pictogramas = new VisorPictogramas();
    this.botones = [];
    this.vector = new THREE.Vector3();
    this.frente = new THREE.Vector3();
    this.visible = true;
    leerCatalogo().catch(error => console.error(error));
  }

  async nombre(punto) {
    if (punto.tipo === 'pictogramas') return 'Pictogramas de peligro';
    if (punto.tipo === 'foto') return fotos[punto.fotos[0]]?.titulo ?? 'Foto';
    try {
      return (await leerCatalogo()).get(punto.modelo)?.nombre ?? punto.modelo;
    } catch {
      return punto.modelo;
    }
  }

  setStation(id, shift) {
    this.contenedor.replaceChildren();
    this.botones = (puntos[id] ?? []).map(punto => {
      const boton = document.createElement('button');
      boton.type = 'button';
      boton.className = 'punto';
      boton.dataset.tipo = punto.tipo === 'modelo' ? 'modelo' : 'foto';
      boton.innerHTML = ICONOS[punto.tipo];
      const etiqueta = document.createElement('span');
      etiqueta.className = 'punto-etiqueta';
      boton.append(etiqueta);
      this.nombre(punto).then(nombre => {
        etiqueta.textContent = nombre;
        const prefijo = { modelo: 'Ver modelo 3D: ', foto: 'Ampliar foto: ', pictogramas: 'Explorar: ' };
        boton.setAttribute('aria-label', prefijo[punto.tipo] + nombre);
      });
      boton.addEventListener('pointerdown', event => event.stopPropagation());
      boton.addEventListener('click', () => this.abrir(punto));
      this.contenedor.append(boton);
      const direccion = new THREE.Vector3();
      const yaw = yawAt(punto.pos[0]) - shift;
      const pitch = pitchAt(punto.pos[1]);
      direccion.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
      return { boton, direccion };
    });
  }

  abrir(punto) {
    this.opciones.alAbrir?.();
    let tarea;
    if (punto.tipo === 'modelo') {
      tarea = this.ficha.abrir(punto);
    } else if (punto.tipo === 'pictogramas') {
      tarea = Promise.resolve(this.pictogramas.abrir());
    } else {
      tarea = Promise.resolve(this.visorFotos.abrir(punto.fotos));
    }
    tarea.catch(error => console.error(error));
  }

  setVisible(visible) {
    this.visible = visible;
    this.contenedor.hidden = !visible;
  }

  update(camera, width, height) {
    if (!this.visible) return;
    camera.getWorldDirection(this.frente);
    for (const { boton, direccion } of this.botones) {
      const delante = direccion.dot(this.frente) > 0.15;
      if (delante) {
        this.vector.copy(direccion).multiplyScalar(10).project(camera);
        const x = (this.vector.x + 1) / 2 * width;
        const y = (1 - this.vector.y) / 2 * height;
        const dentro = x > -30 && x < width + 30 && y > -30 && y < height + 30;
        boton.hidden = !dentro;
        if (dentro) boton.style.transform = `translate(${x}px, ${y}px)`;
      } else {
        boton.hidden = true;
      }
    }
  }
}
