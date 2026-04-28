import { HospitalMap } from "@/components/map/HospitalMap";
import { Sidebar } from "@/components/sidebar/Sidebar";

export default function HomePage() {
  return (
    <main className="flex h-dvh w-full overflow-hidden bg-background">
      <Sidebar />
      <section className="min-w-0 flex-1">
        <HospitalMap />
      </section>
    </main>
  );
}
