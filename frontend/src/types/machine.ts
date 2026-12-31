export type MachineStatus =
  | 'healthy'
  | 'warning'
  | 'critical'
  | 'learning'
  | 'unknown'

export type ProductType = 'L' | 'M' | 'H'

export interface Machine {
  id: number
  machine_code: string
  name: string
  machine_type: string
  status: MachineStatus
}

export interface MachineCreate {
  machine_code: string
  name: string
  machine_type: string
  status?: MachineStatus
}

export interface SensorReadingCreate {
  machine_id: number
  product_type: ProductType
  air_temperature: number
  process_temperature: number
  rotational_speed: number
  torque: number
  tool_wear: number
}

export interface SensorReading {
  id: number
  machine_id: number
  product_type: ProductType
  air_temperature: number
  process_temperature: number
  rotational_speed: number
  torque: number
  tool_wear: number
  recorded_at: string
}

export interface LatestPrediction {
  failure_probability: number
  threshold: number
  predicted_failure: boolean
  created_at: string
}

export interface MachineHealth {
  machine: Machine
  latest_sensor_reading: SensorReading | null
  latest_prediction: LatestPrediction | null
}

export interface MetricSummary {
  average: number | null
  minimum: number | null
  maximum: number | null
}

export interface MachineMetrics {
  machine_id: number
  reading_count: number
  period_start: string | null
  period_end: string | null
  air_temperature: MetricSummary
  process_temperature: MetricSummary
  rotational_speed: MetricSummary
  torque: MetricSummary
  tool_wear: MetricSummary
}

export interface FailurePredictionRequest {
  Type: string
  'Air temperature [K]': number
  'Process temperature [K]': number
  'Rotational speed [rpm]': number
  'Torque [Nm]': number
  'Tool wear [min]': number
}

export interface FailurePredictionResponse {
  failure_probability: number
  prediction: number
  threshold: number
  status: string
}

export interface AnomalyDetectionResponse {
  anomaly_score: number
  is_anomaly: boolean
  status: string
}
