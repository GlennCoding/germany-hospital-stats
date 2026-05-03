"use client";

import type { ReactNode } from "react";
import {
  Building2,
  MapPinned,
  Search,
  SlidersHorizontal,
  Stethoscope,
} from "lucide-react";
import { BundeslandPanel } from "@/components/sidebar/BundeslandPanel";
import { CustomRegionPanel } from "@/components/sidebar/CustomRegionPanel";
import { HospitalSearchPanel } from "@/components/sidebar/HospitalSearchPanel";
import { ICDSearchPanel } from "@/components/sidebar/ICDSearchPanel";
import { OPSSearchPanel } from "@/components/sidebar/OPSSearchPanel";
import { cn } from "@/lib/utils";
import { useFilterStore } from "@/store/useFilterStore";
import type { RegionMode, SidebarPanel } from "@/types";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "../ui/select";

interface NavItem {
  label: string;
  panel: SidebarPanel;
  icon: ReactNode;
  regionMode?: RegionMode;
}

const navItems: NavItem[] = [
  {
    label: "Hospital Search",
    panel: "hospitalSearch",
    icon: <Building2 className="size-4" />,
  },
  {
    label: "Bundesland",
    panel: "bundesland",
    icon: <MapPinned className="size-4" />,
    regionMode: "bundesland",
  },
  {
    label: "Custom Region",
    panel: "customRegion",
    icon: <SlidersHorizontal className="size-4" />,
    regionMode: "customRegion",
  },
  {
    label: "ICD Search",
    panel: "icdSearch",
    icon: <Search className="size-4" />,
  },
  {
    label: "OPS Search",
    panel: "opsSearch",
    icon: <Stethoscope className="size-4" />,
  },
];

const panelContent: Record<SidebarPanel, ReactNode> = {
  bundesland: <BundeslandPanel />,
  customRegion: <CustomRegionPanel />,
  icdSearch: <ICDSearchPanel />,
  opsSearch: <OPSSearchPanel />,
  hospitalSearch: <HospitalSearchPanel />,
};

export function Sidebar() {
  const activeSidebarPanel = useFilterStore((state) => state.activeSidebarPanel);
  const setActiveSidebarPanel = useFilterStore(
    (state) => state.setActiveSidebarPanel,
  );
  const year = useFilterStore((state) => state.year);
  const setYear = useFilterStore((state) => state.setYear);
  const setRegionMode = useFilterStore((state) => state.setRegionMode);
  const selectBundesland = useFilterStore((state) => state.selectBundesland);
  const clearPin = useFilterStore((state) => state.clearPin);
  const setSelectedICD = useFilterStore((state) => state.setSelectedICD);
  const setSelectedOPS = useFilterStore((state) => state.setSelectedOPS);
  const disableComparison = useFilterStore((state) => state.disableComparison);

  function handleSelect(item: NavItem) {
    setActiveSidebarPanel(item.panel);

    if (item.panel !== "bundesland") {
      selectBundesland(null);
      disableComparison();
    }

    if (item.panel !== "customRegion") {
      clearPin();
      disableComparison();
    }

    if (item.panel !== "icdSearch") {
      setSelectedICD(null);
    }

    if (item.panel !== "opsSearch") {
      setSelectedOPS(null);
    }

    if (item.regionMode) {
      setRegionMode(item.regionMode);
    }
  }

  return (
    <aside className="flex h-full w-95 shrink-0 flex-col border-r bg-card">
      <div className="border-b px-6 py-6">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
          Hospital Map App
        </p>
        <h1 className="mt-3 text-2xl font-semibold text-foreground">
          Explore Germany
        </h1>
        <p className="mt-2 text-sm leading-6 text-muted-foreground">
          Switch between region views and search workflows from a single control
          surface.
        </p>
      </div>

      <nav className="border-b px-4 py-4">
        <div className="[@media(min-height:1600px)]:hidden space-y-3">
          <Select
            value={activeSidebarPanel}
            onValueChange={(panel) => {
              const navItem = navItems.find((i) => i.panel === panel);
              if (navItem) {
                handleSelect(navItem);
              }
            }}
          >
            <SelectTrigger className="bg-background">
              <SelectValue placeholder="Select a Mode" />
            </SelectTrigger>
            <SelectContent>
              {navItems.map((item, i) => (
                <SelectItem key={i} value={item.panel}>
                  <div className="flex gap-3">
                    {item.icon}
                    <span>{item.label}</span>
                  </div>
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Select value={year.toString()} onValueChange={(y) => setYear(parseInt(y))}>
            <SelectTrigger className="bg-background">
              <SelectValue placeholder="Select a Year" />
            </SelectTrigger>
            <SelectContent>
              {Array.from({ length: 17 }, (_, i) => 2008 + i).map((y) => (
                <SelectItem key={y} value={y.toString()}>
                  {y}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <ul className="space-y-2 [@media(max-height:1600px)]:hidden">
          {navItems.map((item) => {
            const isActive = item.panel === activeSidebarPanel;

            return (
              <li key={item.panel}>
                <button
                  type="button"
                  onClick={() => handleSelect(item)}
                  className={cn(
                    "flex w-full items-center gap-3 rounded-lg border px-4 py-3 text-left text-sm font-medium transition-colors",
                    isActive
                      ? "border-primary/20 bg-primary/10 text-primary"
                      : "border-transparent bg-background text-foreground hover:border-border hover:bg-accent hover:text-accent-foreground",
                  )}
                >
                  {item.icon}
                  <span>{item.label}</span>
                </button>
              </li>
            );
          })}
        </ul>
      </nav>

      <div className="min-h-0 flex-1 px-6 py-6 overflow-y-auto">
        {panelContent[activeSidebarPanel]}
      </div>
    </aside>
  );
}
