<script setup lang="ts">
import { useToasts } from '../composables/useToasts'

const { toasts, dismiss } = useToasts()
</script>

<template>
  <div class="toast-host" aria-live="polite">
    <TransitionGroup name="toast">
      <div
        v-for="toast in toasts"
        :key="toast.id"
        class="toast"
        :class="{ 'toast--error': toast.variant === 'error' }"
        role="status"
      >
        <span class="toast__message">{{ toast.message }}</span>
        <button
          class="toast__close"
          type="button"
          aria-label="Dismiss notification"
          @click="dismiss(toast.id)"
        >
          &times;
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped lang="scss">
.toast-host {
  position: fixed;
  top: 22px;
  right: 22px;
  z-index: 50;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 10px;
  pointer-events: none;
}

.toast {
  pointer-events: auto;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 12px 16px 12px 20px;
  background: var(--accent);
  color: #fff;
  border-radius: var(--radius-pill);
  box-shadow: var(--shadow);
  font-weight: 500;

  &--error {
    background: #c0294c;
  }
}

.toast__close {
  border: none;
  background: transparent;
  color: #fff;
  font-size: 20px;
  line-height: 1;
  padding: 0 2px;
  opacity: 0.85;

  &:hover {
    opacity: 1;
  }
}

.toast-enter-active,
.toast-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}
.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
</style>
