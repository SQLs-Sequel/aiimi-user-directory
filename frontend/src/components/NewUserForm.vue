<script setup lang="ts">
import { reactive, ref } from 'vue'
import type { NewUser, FieldErrors } from '../types'
import { createUser, ApiError } from '../api'
import { useToasts } from '../composables/useToasts'

const emit = defineEmits<{ (e: 'created'): void }>()

const { push } = useToasts()

// Same rules the backend enforces, applied client-side for instant feedback.
// UK numbers: strip formatting, treat +44 / 0044 as a leading 0, then expect
// 0 followed by 9–10 digits.
const PHONE_RE = /^0\d{9,10}$/
const EMAIL_RE = /^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$/

const form = reactive<NewUser>({
  firstName: '',
  lastName: '',
  jobTitle: '',
  phone: '',
  email: '',
})

const errors = reactive<FieldErrors>({})
const submitting = ref(false)

function normalisePhone(value: string): string {
  let v = value.replace(/[\s()\-]/g, '')
  if (v.startsWith('+44')) v = '0' + v.slice(3)
  else if (v.startsWith('0044')) v = '0' + v.slice(4)
  return v
}

function clearErrors() {
  for (const key of Object.keys(errors)) delete errors[key]
}

function validate(): boolean {
  clearErrors()

  if (!form.firstName.trim()) errors.firstName = 'First name is required'
  if (!form.lastName.trim()) errors.lastName = 'Last name is required'
  if (!form.jobTitle.trim()) errors.jobTitle = 'Job title is required'

  if (!form.phone.trim()) {
    errors.phone = 'Phone is required'
  } else if (!PHONE_RE.test(normalisePhone(form.phone))) {
    errors.phone = 'Enter a valid UK phone number'
  }

  if (!form.email.trim()) {
    errors.email = 'Email is required'
  } else if (!EMAIL_RE.test(form.email.trim())) {
    errors.email = 'Enter a valid email address'
  }

  return Object.keys(errors).length === 0
}

async function handleSubmit() {
  if (submitting.value) return
  if (!validate()) return

  submitting.value = true
  try {
    await createUser({
      firstName: form.firstName.trim(),
      lastName: form.lastName.trim(),
      jobTitle: form.jobTitle.trim(),
      phone: form.phone.trim(),
      email: form.email.trim(),
    })
    push('New user added!')
    reset()
    emit('created')
  } catch (err) {
    if (err instanceof ApiError) {
      if (err.status === 409) {
        errors.email = 'A user with this email already exists'
      } else if (err.status === 422) {
        Object.assign(errors, err.fieldErrors)
      } else {
        push(err.message || 'Could not create user.', 'error')
      }
    } else {
      push('Could not reach the server. Is the API running?', 'error')
    }
  } finally {
    submitting.value = false
  }
}

function reset() {
  form.firstName = ''
  form.lastName = ''
  form.jobTitle = ''
  form.phone = ''
  form.email = ''
  clearErrors()
}
</script>

<template>
  <form class="new-user" novalidate @submit.prevent="handleSubmit">
    <div class="new-user__grid">
      <div class="field field--wide">
        <input
          class="field__input"
          :class="{ 'field__input--error': errors.firstName }"
          type="text"
          placeholder="First name"
          aria-label="First name"
          v-model="form.firstName"
        />
        <p v-if="errors.firstName" class="field__error">{{ errors.firstName }}</p>
      </div>

      <div class="field field--wide">
        <input
          class="field__input"
          :class="{ 'field__input--error': errors.lastName }"
          type="text"
          placeholder="Last name"
          aria-label="Last name"
          v-model="form.lastName"
        />
        <p v-if="errors.lastName" class="field__error">{{ errors.lastName }}</p>
      </div>

      <div class="field">
        <input
          class="field__input"
          :class="{ 'field__input--error': errors.jobTitle }"
          type="text"
          placeholder="Job title"
          aria-label="Job title"
          v-model="form.jobTitle"
        />
        <p v-if="errors.jobTitle" class="field__error">{{ errors.jobTitle }}</p>
      </div>

      <div class="field">
        <input
          class="field__input"
          :class="{ 'field__input--error': errors.phone }"
          type="tel"
          placeholder="Phone"
          aria-label="Phone"
          v-model="form.phone"
        />
        <p v-if="errors.phone" class="field__error">{{ errors.phone }}</p>
      </div>

      <div class="field">
        <input
          class="field__input"
          :class="{ 'field__input--error': errors.email }"
          type="email"
          placeholder="Email"
          aria-label="Email"
          v-model="form.email"
        />
        <p v-if="errors.email" class="field__error">{{ errors.email }}</p>
      </div>
    </div>

    <button class="new-user__submit" type="submit" :disabled="submitting">
      {{ submitting ? 'Creating…' : 'Create' }}
    </button>
  </form>
</template>

<style scoped lang="scss">
.new-user {
  background: #fff;
  border-radius: var(--radius-panel);
  padding: 32px;
  box-shadow: var(--shadow);
}

.new-user__grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 18px;
}

.field {
  grid-column: span 2;
  display: flex;
  flex-direction: column;
  gap: 6px;

  &--wide {
    grid-column: span 3;
  }
}

.field__input {
  width: 100%;
  border: 1.5px solid var(--input-border);
  border-radius: var(--radius-pill);
  padding: 14px 20px;
  color: #1a1a1a;
  outline: none;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;

  &::placeholder {
    color: var(--placeholder);
  }

  &:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(230, 50, 110, 0.15);
  }

  &--error {
    border-color: var(--error);
  }
}

.field__error {
  color: var(--error);
  font-size: 12px;
  padding-left: 8px;
}

.new-user__submit {
  display: block;
  margin: 22px auto 0;
  border: none;
  background: var(--accent);
  color: #fff;
  font-weight: 600;
  padding: 12px 34px;
  border-radius: var(--radius-pill);
  transition: background 0.15s ease;

  &:hover:not(:disabled) {
    background: var(--accent-hover);
  }
  &:active:not(:disabled) {
    background: var(--accent-active);
  }
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
}

@media (max-width: 640px) {
  .new-user__grid {
    grid-template-columns: 1fr;
  }
  .field,
  .field--wide {
    grid-column: span 1;
  }
}
</style>
