import { redirect } from 'next/navigation'

export default function RootPage() {
  // Redirect root page to Korean version by default
  redirect('/ko')
}
