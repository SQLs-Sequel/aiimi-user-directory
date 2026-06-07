<script setup lang="ts">
import { ref, computed } from 'vue'
import type { User } from './types'
import { getUser } from './api'
import SearchBar from './components/SearchBar.vue'
import UserCard from './components/UserCard.vue'
import NewUserForm from './components/NewUserForm.vue'
import ToastHost from './components/ToastHost.vue'

const cards = ref<User[]>([])
const showForm = ref(false)

// Drives the layout: empty state centres the search bar vertically; once there
// are cards or the form is open, content anchors to the top.
const hasContent = computed(() => cards.value.length > 0 || showForm.value)

function addCard(user: User) {
  // De-dupe by id so selecting the same person twice doesn't stack cards.
  if (cards.value.some((c) => c.id === user.id)) return
  cards.value.push(user)
}

async function onSelect(user: User) {
// Re-fetch the selected user by id so the card always reflects current
// server state rather than the (possibly stale) search result.
  try {
    const fresh = await getUser(user.id)
    addCard(fresh)
  } catch {
    addCard(user)
  }
}

function onSubmit(users: User[]) {
  users.forEach(addCard)
}

function removeCard(id: number) {
  cards.value = cards.value.filter((c) => c.id !== id)
}

function onCreated() {
  showForm.value = false
}

function toggleForm() {
  showForm.value = !showForm.value
}
</script>

<template>
  <ToastHost />

  <main class="app" :class="{ 'app--has-content': hasContent }">
    <div class="app__inner">
      <SearchBar @select="onSelect" @submit="onSubmit" />

      <section v-if="cards.length" class="results">
        <TransitionGroup name="card">
          <UserCard
            v-for="user in cards"
            :key="user.id"
            :user="user"
            @remove="removeCard"
          />
        </TransitionGroup>
      </section>

      <Transition name="form">
        <NewUserForm v-if="showForm" @created="onCreated" />
      </Transition>
    </div>

    <button class="new-user-toggle" type="button" @click="toggleForm">
      New User <span aria-hidden="true">+</span>
    </button>
  </main>
</template>

<style scoped lang="scss">
.app {
  min-height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 24px 120px;
  transition: justify-content 0.2s ease;

  &--has-content {
    justify-content: flex-start;
    padding-top: 96px;
  }
}

.app__inner {
  width: 100%;
  max-width: var(--maxw);
  display: flex;
  flex-direction: column;
  gap: 40px;
}

.results {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: var(--gap);
  position: relative;
}

.new-user-toggle {
  position: fixed;
  bottom: 28px;
  left: 50%;
  transform: translateX(-50%);
  border: none;
  background: var(--accent);
  color: #fff;
  font-weight: 600;
  padding: 12px 26px;
  border-radius: var(--radius-pill);
  box-shadow: var(--shadow);
  transition: background 0.15s ease, transform 0.15s ease;

  &:hover {
    background: var(--accent-hover);
  }
  &:active {
    background: var(--accent-active);
    transform: translateX(-50%) scale(0.98);
  }
}
</style>
