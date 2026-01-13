import React, { useContext } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  Home,
  Users,
  MessageSquare,
  Settings,
  Activity,
  Shield,
  BarChart3,
  X,
} from 'lucide-react';
import { AuthContext } from '../../context/AuthContext';

export const Sidebar = ({ isOpen, toggleSidebar, onTabChange }) => {
  const { user } = useContext(AuthContext);
  const location = useLocation();
  const navigate = useNavigate();

  const isActive = (path) => location.pathname === path;

  const handleNavigation = (path, tab) => {
    if (tab && onTabChange) {
      onTabChange(tab);
    }
    navigate(path);
    toggleSidebar();
  };

  const navItems = {
    patient: [
      { path: '/patient/dashboard', label: 'Dashboard', icon: Home, tab: 'vitals' },
      { path: '/patient/dashboard', label: 'My Vitals', icon: Activity, tab: 'vitals' },
      { path: '/patient/dashboard', label: 'Find Consultant', icon: Users, tab: 'consultants' },
      { path: '/patient/dashboard', label: 'Chat', icon: MessageSquare, tab: 'chat' },
      { path: '/patient/dashboard', label: 'Profile', icon: Settings, tab: 'profile' },
    ],
    consultant: [
      { path: '/consultant/dashboard', label: 'Dashboard', icon: Home, tab: 'pending' },
      { path: '/consultant/dashboard', label: 'My Patients', icon: Users, tab: 'active' },
      { path: '/consultant/dashboard', label: 'Chat', icon: MessageSquare, tab: 'chat' },
      { path: '/consultant/dashboard', label: 'Profile', icon: Settings, tab: 'profile' },
    ],
    admin: [
      { path: '/admin/dashboard', label: 'Dashboard', icon: Home },
      { path: '/admin/users', label: 'Users', icon: Users },
      { path: '/admin/stats', label: 'Statistics', icon: BarChart3 },
    ],
  };

  const items = navItems[user?.role] || [];

  return (
    <>
      {/* Mobile Overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/50 lg:hidden z-30"
          onClick={toggleSidebar}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed lg:static inset-y-16 left-0 w-64 bg-gray-900 text-white transform transition-transform duration-300 z-30 ${
          isOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        <div className="p-4 flex justify-between items-center lg:hidden">
          <span className="font-bold">Menu</span>
          <button
            onClick={toggleSidebar}
            className="p-1 hover:bg-gray-800 rounded-lg"
          >
            <X size={20} />
          </button>
        </div>

        <nav className="px-4 py-6 space-y-2">
          {items.map(({ path, label, icon: Icon, tab }) => (
            <button
              key={label}
              onClick={() => handleNavigation(path, tab)}
              className={`w-full flex items-center gap-3 px-4 py-2 rounded-lg transition-colors ${
                isActive(path)
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-300 hover:bg-gray-800'
              }`}
            >
              <Icon size={20} />
              <span>{label}</span>
            </button>
          ))}
        </nav>
      </aside>
    </>
  );
};
