package pe.uni.spherecapture

import kotlin.math.abs
import kotlin.math.acos
import kotlin.math.asin
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.sin
import kotlin.math.sqrt

/*
 * Convenciones (las mismas que usa Hugin/PanoTools):
 *  - Mundo: X = "este", Y = "norte", Z = arriba. Con TYPE_GAME_ROTATION_VECTOR el "norte" es
 *    arbitrario, por eso todo se mide relativo al yaw del inicio de la sesión.
 *  - yaw   > 0: la cámara gira a la derecha (horario visto desde arriba).
 *  - pitch > 0: la cámara mira hacia arriba.
 *  - roll  > 0: la cámara rota en sentido horario (visto por el usuario, desde detrás del móvil).
 *  - Teléfono en vertical (portrait): derecha de la imagen = +X del dispositivo,
 *    arriba de la imagen = +Y del dispositivo, la cámara trasera mira hacia -Z del dispositivo.
 */

data class Vec3(val x: Double, val y: Double, val z: Double) {
    operator fun plus(o: Vec3) = Vec3(x + o.x, y + o.y, z + o.z)
    operator fun minus(o: Vec3) = Vec3(x - o.x, y - o.y, z - o.z)
    operator fun times(s: Double) = Vec3(x * s, y * s, z * s)
    fun dot(o: Vec3) = x * o.x + y * o.y + z * o.z
    fun cross(o: Vec3) = Vec3(y * o.z - z * o.y, z * o.x - x * o.z, x * o.y - y * o.x)
    fun norm() = sqrt(dot(this))
    fun normalized(): Vec3 {
        val n = norm()
        return if (n < 1e-12) this else this * (1.0 / n)
    }
}

fun Double.toRad() = Math.toRadians(this)
fun Double.toDeg() = Math.toDegrees(this)

/** Normaliza un ángulo a (-180, 180]. */
fun wrapDeg(a: Double): Double {
    var x = a % 360.0
    if (x <= -180.0) x += 360.0
    if (x > 180.0) x -= 360.0
    return x
}

/** Dirección (vector unitario en el mundo) para un yaw/pitch dados en grados. */
fun directionOf(yawDeg: Double, pitchDeg: Double): Vec3 {
    val y = yawDeg.toRad()
    val p = pitchDeg.toRad()
    return Vec3(sin(y) * cos(p), cos(y) * cos(p), sin(p))
}

/** Ángulo en grados entre dos vectores unitarios. */
fun angleBetweenDeg(a: Vec3, b: Vec3): Double = acos(a.dot(b).coerceIn(-1.0, 1.0)).toDeg()

/**
 * Pose de la cámara en el mundo: ejes derecha / arriba / adelante de la imagen.
 * Se obtiene directamente de la matriz de rotación del sensor, así que no sufre el
 * "gimbal lock" de SensorManager.getOrientation() al apuntar al cénit o al nadir.
 */
data class CameraPose(val right: Vec3, val up: Vec3, val forward: Vec3, val timestampNs: Long) {

    /** yaw/pitch/roll absolutos (yaw relativo al norte arbitrario del sensor). */
    fun yprAbsolute(): Triple<Double, Double, Double> {
        val f = forward
        val pitch = asin(f.z.coerceIn(-1.0, 1.0)).toDeg()
        val cosP = sqrt(f.x * f.x + f.y * f.y)
        return if (cosP > 0.05) {
            val yaw = atan2(f.x, f.y).toDeg()
            val roll = atan2(-right.z, up.z).toDeg()
            Triple(yaw, pitch, roll)
        } else {
            // Cerca del cénit/nadir yaw y roll se confunden: se fija roll = 0 y todo el giro va al yaw.
            val yaw = atan2(-right.y, right.x).toDeg()
            Triple(yaw, pitch, 0.0)
        }
    }

    /** Proyecta una dirección del mundo a coordenadas de cámara (x derecha, y arriba, z adelante). */
    fun toCamera(dirWorld: Vec3) = Vec3(dirWorld.dot(right), dirWorld.dot(up), dirWorld.dot(forward))

    companion object {
        /**
         * @param r matriz 3x3 (fila mayor) de SensorManager.getRotationMatrixFromVector,
         *          que transforma coordenadas del dispositivo a coordenadas del mundo.
         */
        fun fromRotationMatrix(r: FloatArray, timestampNs: Long): CameraPose {
            val right = Vec3(r[0].toDouble(), r[3].toDouble(), r[6].toDouble())   // columna 0 = +X disp.
            val up = Vec3(r[1].toDouble(), r[4].toDouble(), r[7].toDouble())      // columna 1 = +Y disp.
            val back = Vec3(r[2].toDouble(), r[5].toDouble(), r[8].toDouble())    // columna 2 = +Z disp.
            return CameraPose(right, up, back * -1.0, timestampNs)
        }
    }
}

/** Ángulos medidos para guardar: yaw relativo al inicio de la sesión. */
data class Ypr(val yaw: Double, val pitch: Double, val roll: Double)

fun CameraPose.yprRelative(yaw0: Double): Ypr {
    val (y, p, r) = yprAbsolute()
    return Ypr(wrapDeg(y - yaw0), p, r)
}

/** Distancia angular "humana" de yaw (para el mini-mapa). */
fun yawDistance(a: Double, b: Double) = abs(wrapDeg(a - b))
