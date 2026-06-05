import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuthStore } from "@/store/authStore";
import NeoButton from "@/components/ui/NeoButton";

const navItems = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/convert", label: "Convert" },
  { to: "/history", label: "History" },
  { to: "/analytics", label: "Analytics" },
];

export default function AppLayout({ children }: { children: React.ReactNode }) {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-neo-yellow flex">
      <aside className="w-64 border-r-4 border-black bg-white p-6 flex flex-col shrink-0">
        <div className="mb-8">
          <h1 className="text-2xl font-black leading-tight">Playlistify</h1>
          <p className="text-xs font-bold mt-1 uppercase">Universal Playlist Hub</p>
        </div>

        <nav className="space-y-3 flex-1">
          {navItems.map((item) => (
            <Link
              key={item.to}
              to={item.to}
              className={`neo-nav-link ${
                location.pathname === item.to ? "neo-nav-link-active" : "bg-white"
              }`}
            >
              {item.label}
            </Link>
          ))}
          {user?.is_admin && (
            <Link
              to="/admin"
              className={`neo-nav-link ${
                location.pathname === "/admin" ? "neo-nav-link-active" : "bg-neo-pink"
              }`}
            >
              Admin
            </Link>
          )}
        </nav>

        <div className="border-t-4 border-black pt-4 mt-4">
          <p className="font-black text-sm truncate">{user?.full_name || user?.username}</p>
          <p className="text-xs font-bold text-gray-600 truncate mb-3">{user?.email}</p>
          <NeoButton variant="secondary" fullWidth onClick={handleLogout}>
            Sign Out
          </NeoButton>
        </div>
      </aside>

      <main className="flex-1 overflow-auto">{children}</main>
    </div>
  );
}
