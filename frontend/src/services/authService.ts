import { api } from './api'

export interface AuthUser {
  id: number
  email: string
  full_name: string | null
  is_email_verified: boolean
  auth_provider: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  expires_in: number
  user: AuthUser
}

const TOKEN_KEY = 'mechsense_access_token'

export const getAccessToken = () => sessionStorage.getItem(TOKEN_KEY)

export const saveAccessToken = (token: string) => {
  sessionStorage.setItem(TOKEN_KEY, token)
}

export const clearAccessToken = () => {
  sessionStorage.removeItem(TOKEN_KEY)
}

export const requestEmailOTP = async (email: string) => {
  const response = await api.post('/auth/email/request-otp', { email })
  return response.data as { message: string }
}

export const verifyEmailOTP = async (email: string, otp: string) => {
  const response = await api.post<AuthResponse>('/auth/email/verify-otp', {
    email,
    otp,
  })
  saveAccessToken(response.data.access_token)
  return response.data
}

export const loginWithGoogle = async (idToken: string) => {
  const response = await api.post<AuthResponse>('/auth/google', {
    id_token: idToken,
  })
  saveAccessToken(response.data.access_token)
  return response.data
}

export const getCurrentUser = async () => {
  const response = await api.get<AuthUser>('/auth/me')
  return response.data
}

export const logout = async () => {
  try {
    await api.post('/auth/logout')
  } finally {
    clearAccessToken()
  }
}
