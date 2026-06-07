<script setup lang="ts">
import { computed } from 'vue'
import type { User } from '../types'

const props = defineProps<{ user: User }>()
const emit = defineEmits<{ (e: 'remove', id: number): void }>()

// Monogram shown in the card's left gutter (matches the empty avatar slot in
// the spec). First initial + last initial, uppercased.
const initials = computed(() => {
  const first = props.user.firstName.charAt(0)
  const last = props.user.lastName.charAt(0)
  return `${first}${last}`.toUpperCase()
})
</script>

<template>
  <article class="user-card">
    <button
      class="user-card__remove"
      type="button"
      :aria-label="`Remove ${user.firstName} ${user.lastName}`"
      @click="emit('remove', user.id)"
    >
      &times;
    </button>

    <div class="user-card__avatar" aria-hidden="true">{{ initials }}</div>

    <div class="user-card__body">
      <h3 class="user-card__name">{{ user.firstName }} {{ user.lastName }}</h3>
      <p class="user-card__title">{{ user.jobTitle }}</p>
      <a class="user-card__line" :href="`tel:${user.phone.replace(/\s+/g, '')}`">
        {{ user.phone }}
      </a>
      <a class="user-card__line" :href="`mailto:${user.email}`">
        {{ user.email }}
      </a>
    </div>
  </article>
</template>

<style scoped lang="scss">
.user-card {
  position: relative;
  display: flex;
  gap: 18px;
  padding: 22px 24px;
  background: var(--surface);
  border: 1px solid var(--card-border);
  border-radius: var(--radius-card);
  transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;

  &:hover {
    transform: translateY(-2px);
    border-color: rgba(255, 255, 255, 0.85);
    box-shadow: var(--shadow);
  }
}

.user-card__avatar {
  flex: 0 0 auto;
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: rgba(230, 50, 110, 0.15);
  color: var(--accent);
  border: 1px solid rgba(230, 50, 110, 0.4);
  font-weight: 600;
  font-size: 14px;
  letter-spacing: 0.5px;
}

.user-card__body {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.user-card__name {
  font-size: 16px;
  font-weight: 600;
}

.user-card__title {
  color: var(--text-muted);
  margin-bottom: 4px;
}

.user-card__line {
  color: var(--text-muted);
  word-break: break-word;
  transition: color 0.15s ease;

  &:hover {
    color: var(--text);
  }
}

.user-card__remove {
  position: absolute;
  top: 8px;
  right: 12px;
  border: none;
  background: transparent;
  color: var(--text-muted);
  font-size: 22px;
  line-height: 1;
  padding: 2px 6px;
  border-radius: 8px;
  opacity: 0;
  transition: opacity 0.15s ease, color 0.15s ease;

  .user-card:hover & {
    opacity: 1;
  }

  &:hover {
    color: var(--accent);
  }
}
</style>
