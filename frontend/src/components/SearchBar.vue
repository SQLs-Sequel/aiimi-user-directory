<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import type { User } from '../types'
import { searchUsers } from '../api'
import { useToasts } from '../composables/useToasts'

const MIN_CHARS = 2
const DEBOUNCE_MS = 250

const emit = defineEmits<{
  (e: 'select', user: User): void
  (e: 'submit', users: User[]): void
}>()

const { push } = useToasts()

const query = ref('')
const matches = ref<User[]>([])
const isOpen = ref(false)
const activeIndex = ref(-1)
const loading = ref(false)

let debounceTimer: number | undefined
// Monotonic token so a slow earlier request can't overwrite a newer one.
let requestToken = 0

const showDropdown = computed(
  () => isOpen.value && query.value.trim().length >= MIN_CHARS,
)

watch(query, (value) => {
  activeIndex.value = -1
  window.clearTimeout(debounceTimer)

  if (value.trim().length < MIN_CHARS) {
    matches.value = []
    isOpen.value = false
    return
  }

  debounceTimer = window.setTimeout(runSearch, DEBOUNCE_MS)
})

async function runSearch() {
  const term = query.value.trim()
  if (term.length < MIN_CHARS) return

  const token = ++requestToken
  loading.value = true
  try {
    const results = await searchUsers(term)
    if (token !== requestToken) return // a newer search superseded this one
    matches.value = results
    isOpen.value = true
  } catch {
    if (token !== requestToken) return
    matches.value = []
    isOpen.value = true
    push('Something went wrong while searching. Is the API running?', 'error')
  } finally {
    if (token === requestToken) loading.value = false
  }
}

function selectMatch(user: User) {
  emit('select', user)
  reset()
}

function submit() {
  // If the user has highlighted a suggestion with the keyboard, pick that.
  if (activeIndex.value >= 0 && matches.value[activeIndex.value]) {
    selectMatch(matches.value[activeIndex.value])
    return
  }
  // Otherwise "Go!" adds every current match (handy for surfacing all results).
  if (matches.value.length > 0) {
    emit('submit', matches.value)
    reset()
    return
  }
  if (query.value.trim().length >= MIN_CHARS) {
    push('No users match that search.', 'error')
  }
}

function reset() {
  query.value = ''
  matches.value = []
  isOpen.value = false
  activeIndex.value = -1
}

function move(step: number) {
  if (!showDropdown.value || matches.value.length === 0) return
  const count = matches.value.length
  activeIndex.value = (activeIndex.value + step + count) % count
}

interface Segment {
  text: string
  match: boolean
}

// Split a display name into matched / unmatched segments for highlighting.
// Uses indexOf (case-insensitive) rather than a RegExp so user input never
// needs escaping and can't break the matcher.
function segments(text: string): Segment[] {
  const term = query.value.trim()
  if (!term) return [{ text, match: false }]

  const out: Segment[] = []
  const lowerText = text.toLowerCase()
  const lowerTerm = term.toLowerCase()
  let from = 0

  let idx = lowerText.indexOf(lowerTerm, from)
  while (idx !== -1) {
    if (idx > from) out.push({ text: text.slice(from, idx), match: false })
    out.push({ text: text.slice(idx, idx + term.length), match: true })
    from = idx + term.length
    idx = lowerText.indexOf(lowerTerm, from)
  }
  if (from < text.length) out.push({ text: text.slice(from), match: false })
  return out
}

function fullName(user: User): string {
  return `${user.firstName} ${user.lastName}`
}
</script>

<template>
  <div class="search">
    <div class="search__bar">
      <input
        class="search__input"
        type="text"
        role="combobox"
        autocomplete="off"
        placeholder="Search for a user..."
        aria-label="Search for a user"
        :aria-expanded="showDropdown"
        aria-controls="search-suggestions"
        :aria-activedescendant="activeIndex >= 0 ? `suggestion-${activeIndex}` : undefined"
        v-model="query"
        @keydown.down.prevent="move(1)"
        @keydown.up.prevent="move(-1)"
        @keydown.enter.prevent="submit"
        @keydown.esc.prevent="reset"
        @focus="isOpen = matches.length > 0"
      />
      <button class="search__go" type="button" @click="submit">Go!</button>
    </div>

    <ul
      v-if="showDropdown"
      id="search-suggestions"
      class="suggestions"
      role="listbox"
    >
      <li v-if="matches.length === 0" class="suggestions__empty">
        {{ loading ? 'Searching…' : 'No matches found' }}
      </li>
      <li
        v-for="(user, index) in matches"
        :id="`suggestion-${index}`"
        :key="user.id"
        class="suggestions__item"
        :class="{ 'suggestions__item--active': index === activeIndex }"
        role="option"
        :aria-selected="index === activeIndex"
        @mouseenter="activeIndex = index"
        @mousedown.prevent="selectMatch(user)"
      >
        <template v-for="(seg, i) in segments(fullName(user))" :key="i">
          <mark v-if="seg.match" class="suggestions__highlight">{{ seg.text }}</mark>
          <template v-else>{{ seg.text }}</template>
        </template>
      </li>
    </ul>
  </div>
</template>

<style scoped lang="scss">
.search {
  position: relative;
  width: 100%;
}

.search__bar {
  display: flex;
  align-items: stretch;
  background: #fff;
  border-radius: var(--radius-pill);
  border: 1.5px solid transparent;
  box-shadow: var(--shadow);
  overflow: hidden;
  transition: border-color 0.15s ease;

  &:focus-within {
    border-color: var(--accent);
  }
}

.search__input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  color: #1a1a1a;
  padding: 18px 24px;

  &::placeholder {
    color: var(--placeholder);
  }
}

.search__go {
  flex: 0 0 auto;
  border: none;
  background: var(--accent);
  color: #fff;
  font-weight: 600;
  padding: 0 28px;
  transition: background 0.15s ease;

  &:hover {
    background: var(--accent-hover);
  }
  &:active {
    background: var(--accent-active);
  }
}

.suggestions {
  position: absolute;
  top: calc(100% + 8px);
  left: 0;
  right: 0;
  list-style: none;
  margin: 0;
  padding: 10px;
  background: #fff;
  border: 1.5px solid var(--accent);
  border-radius: var(--radius-panel);
  box-shadow: var(--shadow);
  z-index: 20;
}

.suggestions__item {
  padding: 10px 16px;
  border-radius: 14px;
  color: #1a1a1a;
  cursor: pointer;
  transition: background 0.12s ease;

  &--active {
    background: #f4f4f4;
  }
}

.suggestions__highlight {
  background: var(--highlight);
  color: #1a1a1a;
  border-radius: 3px;
}

.suggestions__empty {
  padding: 10px 16px;
  color: var(--placeholder);
}
</style>
