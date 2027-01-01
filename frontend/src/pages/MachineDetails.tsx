import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  Activity,
  ArrowLeft,
  Cpu,
  RefreshCw,
  ShieldCheck,
  Thermometer,
  Gauge,
  Wrench,
  AlertTriangle,
} from 'lucide-react'

import { machineService } from '../services/machineService'
import type { MachineHealth, MachineMetrics, SensorReading, FailurePredictionRequest, FailurePredictionResponse, AnomalyDetectionResponse } from '../types/machine'
import './MachineDetails.css'

function MachineDetails() {
  const { machineId } = useParams<{ machineId: string }>()
  const machineNumericId = Number(machineId)
  const isValidMachineId = Boolean(machineId) && Number.isInteger(machineNumericId) && machineNumericId > 0

  const [health, setHealth] = useState<MachineHealth | null>(null)
  const [metrics, setMetrics] = useState<MachineMetrics | null>(null)
  const [readings, setReadings] = useState<SensorReading[]>([])
  const [loading, setLoading] = useState(isValidMachineId)
  const [error, setError] = useState<string | null>(null)
  const [failureResult, setFailureResult] = useState<FailurePredictionResponse | null>(null)
  const [anomalyResult, setAnomalyResult] = useState<AnomalyDetectionResponse | null>(null)
  const [failureLoading, setFailureLoading] = useState(false)
  const [anomalyLoading, setAnomalyLoading] = useState(false)
  const [predictionError, setPredictionError] = useState<string | null>(null)
  const [anomalyError, setAnomalyError] = useState<string | null>(null)

  const loadDetails = useCallback(async () => {
    try {
      const [healthData, metricsData, readingsData] = await Promise.all([
        machineService.getMachineHealth(machineNumericId),
        machineService.getMachineMetrics(machineNumericId),
        machineService.getSensorReadings(machineNumericId),
      ])

      setError(null)
      setHealth(healthData)
      setMetrics(metricsData)
      setReadings(readingsData)
    } catch {
      setError('Unable to load machine details. Please check the API connection.')
    } finally {
      setLoading(false)
    }
  }, [machineNumericId])

  useEffect(() => {
    if (isValidMachineId) {
      void Promise.resolve().then(() => loadDetails())
    }
  }, [isValidMachineId, loadDetails])

  const buildPredictionPayload = (): FailurePredictionRequest | null => {
    if (!latestReading) return null

    return {
      Type: latestReading.product_type,
      'Air temperature [K]': latestReading.air_temperature,
      'Process temperature [K]': latestReading.process_temperature,
      'Rotational speed [rpm]': latestReading.rotational_speed,
      'Torque [Nm]': latestReading.torque,
      'Tool wear [min]': latestReading.tool_wear,
    }
  }

  const runFailurePrediction = async () => {
    const payload = buildPredictionPayload()
    if (!payload) return

    setFailureLoading(true)
    setPredictionError(null)

    try {
      const result = await machineService.predictFailure(payload)
      setFailureResult(result)
    } catch {
      setPredictionError('Failure prediction request failed. Please try again.')
    } finally {
      setFailureLoading(false)
    }
  }

  const runAnomalyDetection = async () => {
    const payload = buildPredictionPayload()
    if (!payload) return

    setAnomalyLoading(true)
    setAnomalyError(null)

    try {
      const result = await machineService.detectAnomaly(payload)
      setAnomalyResult(result)
    } catch {
      setAnomalyError('Anomaly detection request failed. Please try again.')
    } finally {
      setAnomalyLoading(false)
    }
  }

  const formatValue = (value: number | null, suffix = '') =>
    value === null ? '—' : `${value.toFixed(2)}${suffix}`

  const latestReading = health?.latest_sensor_reading
  const prediction = health?.latest_prediction
  const displayError = isValidMachineId ? error : 'Invalid machine ID.'

  if (loading) {
    return (
      <main className="machine-details-page">
        <div className="details-message">
          <Activity size={24} />
          <p>Loading machine details...</p>
        </div>
      </main>
    )
  }

  if (displayError || !health || !metrics) {
    return (
      <main className="machine-details-page">
        <div className="details-message error">
          <AlertTriangle size={25} />
          <p>{displayError ?? 'Machine details unavailable.'}</p>
          <button type="button" onClick={() => { setError(null); setLoading(true); void loadDetails() }}>
            Retry
          </button>
          <Link to="/dashboard">Back to dashboard</Link>
        </div>
      </main>
    )
  }

  const machine = health.machine

  return (
    <main className="machine-details-page">
      <header className="details-header">
        <div>
          <Link to="/dashboard" className="back-link">
            <ArrowLeft size={17} />
            Back to dashboard
          </Link>
          <div className="details-eyebrow">ASSET MANAGEMENT / MACHINE DETAILS</div>
          <h1>{machine.name}</h1>
          <p>{machine.machine_code} · {machine.machine_type}</p>
        </div>

        <button
          className="details-refresh"
          type="button"
          onClick={() => { setError(null); setLoading(true); void loadDetails() }}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </header>

      <section className="details-status-panel">
        <div className="details-machine-icon">
          <Cpu size={27} />
        </div>
        <div className="details-machine-info">
          <span>MACHINE STATUS</span>
          <strong>{machine.status.toUpperCase()}</strong>
        </div>
        <div className="details-prototype-note">
          <ShieldCheck size={18} />
          Engineering decision support only
        </div>
      </section>

      <section className="details-section">
        <div className="details-section-heading">
          <div>
            <span className="details-eyebrow">LIVE DATA SNAPSHOT</span>
            <h2>Latest Sensor Readings</h2>
          </div>
        </div>

        <div className="sensor-detail-grid">
          <article className="sensor-detail-card">
            <Thermometer size={20} />
            <span>Air Temperature</span>
            <strong>{formatValue(latestReading?.air_temperature ?? null, ' K')}</strong>
          </article>

          <article className="sensor-detail-card">
            <Thermometer size={20} />
            <span>Process Temperature</span>
            <strong>{formatValue(latestReading?.process_temperature ?? null, ' K')}</strong>
          </article>

          <article className="sensor-detail-card">
            <Gauge size={20} />
            <span>Rotational Speed</span>
            <strong>{formatValue(latestReading?.rotational_speed ?? null, ' RPM')}</strong>
          </article>

          <article className="sensor-detail-card">
            <Activity size={20} />
            <span>Torque</span>
            <strong>{formatValue(latestReading?.torque ?? null, ' Nm')}</strong>
          </article>

          <article className="sensor-detail-card">
            <Wrench size={20} />
            <span>Tool Wear</span>
            <strong>{formatValue(latestReading?.tool_wear ?? null, ' min')}</strong>
          </article>
        </div>

        {!latestReading && (
          <p className="details-empty-note">
            No sensor readings have been recorded for this machine yet.
          </p>
        )}
      </section>

      <section className="details-section">
        <div className="details-section-heading">
          <div>
            <span className="details-eyebrow">PREDICTIVE INTELLIGENCE</span>
            <h2>Failure Prediction</h2>
          </div>
          <button
            type="button"
            className="details-refresh"
            disabled={!latestReading || failureLoading}
            onClick={() => void runFailurePrediction()}
          >
            {failureLoading ? 'Predicting...' : 'Run Failure Prediction'}
          </button>
        </div>

        <div className="prediction-detail-card">
          {failureResult ? (
            <>
              <div>
                <span>Failure Probability</span>
                <strong>{(failureResult.failure_probability * 100).toFixed(2)}%</strong>
              </div>
              <div>
                <span>Prediction Status</span>
                <strong>{failureResult.prediction === 1 ? 'Failure Risk Detected' : 'No Failure Predicted'}</strong>
              </div>
              <div>
                <span>Model Threshold</span>
                <strong>{(failureResult.threshold * 100).toFixed(2)}%</strong>
              </div>
            </>
          ) : prediction ? (
            <>
              <div>
                <span>Saved Failure Probability</span>
                <strong>{(prediction.failure_probability * 100).toFixed(2)}%</strong>
              </div>
              <div>
                <span>Saved Prediction Status</span>
                <strong>{prediction.predicted_failure ? 'Failure Risk Detected' : 'No Failure Predicted'}</strong>
              </div>
              <div>
                <span>Model Threshold</span>
                <strong>{(prediction.threshold * 100).toFixed(2)}%</strong>
              </div>
            </>
          ) : (
            <p>No saved failure prediction is available yet.</p>
          )}
        </div>

        {predictionError && <p className="details-empty-note">{predictionError}</p>}

        <div className="details-section-heading">
          <div>
            <span className="details-eyebrow">ANOMALY MONITORING</span>
            <h2>Anomaly Detection</h2>
          </div>
          <button
            type="button"
            className="details-refresh"
            disabled={!latestReading || anomalyLoading}
            onClick={() => void runAnomalyDetection()}
          >
            {anomalyLoading ? 'Detecting...' : 'Detect Anomaly'}
          </button>
        </div>

        <div className="prediction-detail-card">
          {anomalyResult ? (
            <>
              <div>
                <span>Anomaly Score</span>
                <strong>{anomalyResult.anomaly_score.toFixed(4)}</strong>
              </div>
              <div>
                <span>Detection Result</span>
                <strong>{anomalyResult.is_anomaly ? 'Anomaly Detected' : 'Normal Pattern'}</strong>
              </div>
              <div>
                <span>Model Status</span>
                <strong>{anomalyResult.status}</strong>
              </div>
            </>
          ) : (
            <p>No anomaly detection has been run yet.</p>
          )}
        </div>

        {anomalyError && <p className="details-empty-note">{anomalyError}</p>}

        {!latestReading && (
          <p className="details-empty-note">
            Record a sensor reading before running prediction or anomaly detection.
          </p>
        )}

        <p className="details-empty-note">
          AI outputs are decision-support signals. Engineering review is required before maintenance actions.
        </p>
      </section>

      <section className="details-section">
        <div className="details-section-heading">
          <div>
            <span className="details-eyebrow">HISTORICAL OVERVIEW</span>
            <h2>Sensor Metrics</h2>
          </div>
          <span className="reading-count">{metrics.reading_count} READINGS</span>
        </div>

        <div className="metrics-table-wrapper">
          <table className="metrics-table">
            <thead>
              <tr>
                <th>Metric</th>
                <th>Average</th>
                <th>Minimum</th>
                <th>Maximum</th>
              </tr>
            </thead>
            <tbody>
              {([
                ['Air Temperature', metrics.air_temperature, ' K'],
                ['Process Temperature', metrics.process_temperature, ' K'],
                ['Rotational Speed', metrics.rotational_speed, ' RPM'],
                ['Torque', metrics.torque, ' Nm'],
                ['Tool Wear', metrics.tool_wear, ' min'],
              ] as const).map(([name, summary, unit]) => (
                <tr key={name}>
                  <td>{name}</td>
                  <td>{formatValue(summary.average, unit)}</td>
                  <td>{formatValue(summary.minimum, unit)}</td>
                  <td>{formatValue(summary.maximum, unit)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="details-section">
        <div className="details-section-heading">
          <div>
            <span className="details-eyebrow">RECORDED DATA</span>
            <h2>Sensor Reading History</h2>
          </div>
          <span className="reading-count">{readings.length} RECORDS</span>
        </div>

        {readings.length > 0 ? (
          <div className="metrics-table-wrapper">
            <table className="metrics-table">
              <thead>
                <tr>
                  <th>Recorded At</th>
                  <th>Type</th>
                  <th>Air Temp.</th>
                  <th>Process Temp.</th>
                  <th>Speed</th>
                  <th>Torque</th>
                  <th>Tool Wear</th>
                </tr>
              </thead>
              <tbody>
                {readings.map((reading) => (
                  <tr key={reading.id}>
                    <td>{new Date(reading.recorded_at).toLocaleString()}</td>
                    <td>{reading.product_type}</td>
                    <td>{formatValue(reading.air_temperature)}</td>
                    <td>{formatValue(reading.process_temperature)}</td>
                    <td>{formatValue(reading.rotational_speed)}</td>
                    <td>{formatValue(reading.torque)}</td>
                    <td>{formatValue(reading.tool_wear)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="details-empty-note">
            No historical sensor readings are available yet.
          </p>
        )}
      </section>

      <footer className="details-footer">
        MECHSENSE.AI · PREDICT. PREVENT. UNDERSTAND. IMPROVE.
        <span>PROTOTYPE · DECISION SUPPORT ONLY</span>
      </footer>
    </main>
  )
}

export default MachineDetails
