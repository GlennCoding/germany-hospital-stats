import { HospitalMap } from "@/components/map/HospitalMap";
import { HospitalDetailPanel } from "@/components/panels/HospitalDetailPanel";
import { Sidebar } from "@/components/sidebar/Sidebar";

export default function HomePage() {
  return (
    <main className="flex h-dvh w-full overflow-hidden bg-background min-w-5xl">
      <Sidebar />
      <section className="relative min-w-0 flex-1">
        <HospitalMap />
        <HospitalDetailPanel />
      </section>
    </main>
  );
}
