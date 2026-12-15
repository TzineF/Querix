import {
  LayoutDashboard,
  MessageSquare,
  Table2,
  Database,
  History,
  Zap,
  Settings,
  Bookmark,
  ShieldCheck,
} from "lucide-react";

export const navigation = [
  {
    title: "Overview",
    href: "/overview",
    icon: LayoutDashboard,
  },
  {
    title: "Ask database",
    href: "/ask",
    icon: MessageSquare,
  },
  {
    title: "Schema explorer",
    href: "/schema",
    icon: Table2,
  },
  {
    title: "Connections",
    href: "/connections",
    icon: Database,
  },
  {
    title: "Query history",
    href: "/history",
    icon: History,
  },
  {
    title: "Saved queries",
    href: "/saved",
    icon: Bookmark,
  },
  {
    title: "Background jobs",
    href: "/jobs",
    icon: Zap,
  },
  {
    title: "Audit logs",
    href: "/audit",
    icon: ShieldCheck,
  },
  {
    title: "Settings",
    href: "/settings",
    icon: Settings,
  },
];