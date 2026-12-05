package pe.uni.spherecapture

import android.content.Context
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/**
 * Lee la orientación del teléfono.
 *
 * Usa TYPE_GAME_ROTATION_VECTOR (giroscopio + acelerómetro, SIN magnetómetro): solo necesitamos
 * giros relativos al inicio de la sesión, y así evitamos que el metal de laboratorios y pasillos
 * haga saltar el yaw. Si el teléfono no lo tiene, cae a TYPE_ROTATION_VECTOR.
 *
 * Como la Activity está fija en vertical, no hace falta remapCoordinateSystem: los ejes del
 * dispositivo ya coinciden con los de la imagen (ver Geometry.kt).
 */
class OrientationTracker(context: Context) : SensorEventListener {

    private val sensorManager = context.getSystemService(Context.SENSOR_SERVICE) as SensorManager
    private val sensor: Sensor? =
        sensorManager.getDefaultSensor(Sensor.TYPE_GAME_ROTATION_VECTOR)
            ?: sensorManager.getDefaultSensor(Sensor.TYPE_ROTATION_VECTOR)

    val sensorName: String = when (sensor?.type) {
        Sensor.TYPE_GAME_ROTATION_VECTOR -> "GAME_ROTATION_VECTOR"
        Sensor.TYPE_ROTATION_VECTOR -> "ROTATION_VECTOR"
        else -> "ninguno"
    }
    val available: Boolean get() = sensor != null

    private val _pose = MutableStateFlow<CameraPose?>(null)
    val pose: StateFlow<CameraPose?> = _pose.asStateFlow()

    private val rot = FloatArray(9)

    fun start() {
        sensor?.let { sensorManager.registerListener(this, it, SensorManager.SENSOR_DELAY_GAME) }
    }

    fun stop() {
        sensorManager.unregisterListener(this)
    }

    override fun onSensorChanged(event: SensorEvent) {
        // Algunos dispositivos entregan 5 valores; getRotationMatrixFromVector acepta 4 o 5.
        SensorManager.getRotationMatrixFromVector(rot, event.values)
        _pose.value = CameraPose.fromRotationMatrix(rot, event.timestamp)
    }

    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) = Unit
}
