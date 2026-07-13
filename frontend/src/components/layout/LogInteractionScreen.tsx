import InteractionForm from "../form/InteractionForm";

export default function LogInteractionScreen() {
  return (
    <main className="grid flex-1 grid-cols-1 gap-4 p-4 lg:grid-cols-[3fr_2fr]">
      <section className="rounded-lg border border-slate-200 bg-white p-4">
        <InteractionForm />
      </section>
      <section className="rounded-lg border border-slate-200 bg-white p-4">
        <p className="text-sm text-slate-400">AI assistant coming soon.</p>
      </section>
    </main>
  );
}
