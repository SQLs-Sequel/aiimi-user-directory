import type { User, NewUser, FieldErrors } from './types'

// All requests go through the Vite dev proxy (see vite.config.ts), so we only
// ever need a relative base path.
const BASE_URL = '/api'

/**
 * Thrown for any non-2xx response. Carries the HTTP status and, when the
 * backend returns field-level validation problems, a map of field -> message
 * so the form can show errors inline.
 */
export class ApiError extends Error {
  status: number
  fieldErrors: FieldErrors

  constructor(message: string, status: number, fieldErrors: FieldErrors = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.fieldErrors = fieldErrors
  }
}

// snake_case (from FastAPI/Pydantic) -> camelCase (used throughout the UI).
function toCamel(field: string): string {
  return field.replace(/_([a-z])/g, (_, c: string) => c.toUpperCase())
}

/**
 * FastAPI returns errors in one of two shapes:
 *   - 422: { detail: [{ loc: [...], msg: "..." }, ...] }  (validation)
 *   - other: { detail: "some message" }                   (e.g. 409 conflict)
 * Normalise both into an ApiError.
 */
async function toApiError(response: Response): Promise<ApiError> {
  let detail: unknown
  try {
    const body = await response.json()
    detail = body?.detail
  } catch {
    detail = undefined
  }

  // Validation errors: build a field -> message map.
  if (Array.isArray(detail)) {
    const fieldErrors: FieldErrors = {}
    for (const item of detail) {
      const loc = Array.isArray(item?.loc) ? item.loc : []
      const rawField = loc.length ? String(loc[loc.length - 1]) : 'general'
      const field = toCamel(rawField)
      // Pydantic v2 prefixes custom validator messages with "Value error, ".
      const msg = String(item?.msg ?? 'Invalid value').replace(/^Value error,\s*/, '')
      if (!fieldErrors[field]) fieldErrors[field] = msg
    }
    return new ApiError('Validation failed', response.status, fieldErrors)
  }

  // Plain string detail (or fall back to status text).
  const message = typeof detail === 'string' && detail ? detail : response.statusText
  return new ApiError(message, response.status)
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!response.ok) {
    throw await toApiError(response)
  }
  return response.json() as Promise<T>
}

/** Search users by partial first or last name. Returns full user records. */
export function searchUsers(query: string): Promise<User[]> {
  return request<User[]>(`/users/search?q=${encodeURIComponent(query)}`)
}

/** Fetch a single user by id. */
export function getUser(id: number): Promise<User> {
  return request<User>(`/users/${id}`)
}

/** Create a new user. Throws ApiError(409) on duplicate, ApiError(422) on invalid input. */
export function createUser(payload: NewUser): Promise<User> {
  return request<User>('/users', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}
