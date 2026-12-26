"use client"

import { useAuth, useUser } from "@clerk/nextjs"
import { useRouter } from "next/navigation"
import { useEffect, useSyncExternalStore, type ReactNode } from "react"
import { api } from "@/lib/api"

// Draft forms must initialize from sessionStorage only after hydration.
const subscribe = () => () => {}
const clientReady = () => true
const serverReady = () => false

export function OnboardingRedirectIfComplete({ children }: { children: ReactNode }) {
  const { getToken, isLoaded } = useAuth()
  const router = useRouter()
  const { isLoaded: userLoaded } = useUser()
  const hydrated = useSyncExternalStore(subscribe, clientReady, serverReady)

  useEffect(() => {
    if (!isLoaded) return

    async function check() {
      const token = await getToken()
      if (!token) return
      try {
        const user = await api.users.getMe(token)
        const profileComplete = user?.profile_status && user.profile_status !== "incomplete"
        if (profileComplete) {
          router.replace("/dashboard")
        }
      } catch {
        // Not logged in or API error; stay on onboarding
      }
    }

    check()
  }, [isLoaded, getToken, router])

  if (!hydrated || !userLoaded) {
    return <div aria-busy="true" className="animate-pulse h-64 bg-gray-100 rounded-lg" />
  }
  return <>{children}</>
}
