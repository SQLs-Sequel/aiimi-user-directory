import { ref } from 'vue'

export type ToastVariant = 'success' | 'error'

export interface Toast {
  id: number
  message: string
  variant: ToastVariant
}

// Module-level state so every component shares one toast queue (a simple
// singleton store — no extra state-management library needed for this scope).
const toasts = ref<Toast[]>([])
let nextId = 0

export function useToasts() {
  function push(message: string, variant: ToastVariant = 'success', timeout = 3500): number {
    const id = nextId++
    toasts.value.push({ id, message, variant })
    if (timeout > 0) {
      window.setTimeout(() => dismiss(id), timeout)
    }
    return id
  }

  function dismiss(id: number): void {
    const index = toasts.value.findIndex((t) => t.id === id)
    if (index !== -1) toasts.value.splice(index, 1)
  }

  return { toasts, push, dismiss }
}
