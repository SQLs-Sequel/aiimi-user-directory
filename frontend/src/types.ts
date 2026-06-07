// Mirrors the camelCase shape the API returns (the backend stores snake_case
// internally but serialises to camelCase for the frontend).
export interface User {
  id: number
  firstName: string
  lastName: string
  jobTitle: string
  phone: string
  email: string
}

// A user that hasn't been persisted yet has every field except the id.
export type NewUser = Omit<User, 'id'>

// Maps a field name (e.g. "email") to a human-readable error message.
export interface FieldErrors {
  [field: string]: string
}
