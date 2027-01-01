import { api } from './api'

import type {
  AnomalyDetectionResponse,
  FailurePredictionRequest,
  FailurePredictionResponse,
  Machine,
  MachineHealth,
  MachineMetrics,
  SensorReading,
  SensorReadingCreate,
} from '../types/machine'

export const machineService = {
  async getMachines(): Promise<Machine[]> {
    const response = await api.get<Machine[]>('/machines')
    return response.data
  },

  async getMachineHealth(machineId: number): Promise<MachineHealth> {
    const response = await api.get<MachineHealth>(
      `/machines/${machineId}/health`,
    )
    return response.data
  },

  async getMachineMetrics(machineId: number): Promise<MachineMetrics> {
    const response = await api.get<MachineMetrics>(
      `/machines/${machineId}/metrics`,
    )
    return response.data
  },

  async getSensorReadings(machineId: number): Promise<SensorReading[]> {
    const response = await api.get<SensorReading[]>(
      `/machines/${machineId}/sensor-readings`,
    )
    return response.data
  },

  async createSensorReading(
    payload: SensorReadingCreate,
  ): Promise<SensorReading> {
    const response = await api.post<SensorReading>(
      '/sensor-readings',
      payload,
    )
    return response.data
  },

  async predictFailure(
    payload: FailurePredictionRequest,
  ): Promise<FailurePredictionResponse> {
    const response = await api.post<FailurePredictionResponse>(
      '/predictions/failure',
      payload,
    )
    return response.data
  },

  async detectAnomaly(
    payload: FailurePredictionRequest,
  ): Promise<AnomalyDetectionResponse> {
    const response = await api.post<AnomalyDetectionResponse>(
      '/predictions/anomaly',
      payload,
    )
    return response.data
  },
}
