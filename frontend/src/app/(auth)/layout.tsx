/**
 * Auth layout for login and register pages.
 *
 * Provides a centered card layout for authentication forms.
 */
export default function AuthLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="flex min-h-screen items-center justify-center px-4 py-12">
      <div className="w-full max-w-md">
        <div className="animate-fade-in rounded-2xl border border-slate-700/50 bg-slate-800/60 px-8 py-10 shadow-2xl shadow-black/30 backdrop-blur-sm">
          {children}
        </div>
      </div>
    </div>
  );
}
