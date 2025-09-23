import React, { useState, useRef, useEffect } from 'react';
import { User, Settings, LogOut, Camera, Edit3, Mail, Shield, Bell, Globe, Palette } from 'lucide-react';

const ProfileDropdown = ({ user, logout, onProfileUpdate, authenticatedFetch }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [isEditingProfile, setIsEditingProfile] = useState(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [profileData, setProfileData] = useState({
    username: user?.username || 'User',
    email: user?.email || 'user@example.com',
    profilePicture: user?.profilePicture || null
  });
  const [settings, setSettings] = useState({
    notifications: true,
    autoExecute: false,
    darkMode: true,
    language: 'en',
    units: 'metric'
  });
  
  const dropdownRef = useRef(null);
  const fileInputRef = useRef(null);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsOpen(false);
        setIsEditingProfile(false);
        setIsSettingsOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Fetch profile and settings when opening dropdown
  useEffect(() => {
    const fetchData = async () => {
      if (!isOpen || !authenticatedFetch) return;
      setLoading(true);
      try {
        const [profileRes, settingsRes] = await Promise.all([
          authenticatedFetch('http://localhost:5000/api/user/profile'),
          authenticatedFetch('http://localhost:5000/api/farm/user/settings')
        ]);
        if (profileRes.ok) {
          const profileJson = await profileRes.json();
          const u = profileJson.user || {};
          setProfileData(prev => ({
            ...prev,
            username: u.username || prev.username,
            email: u.email || prev.email,
            profilePicture: u.profilePicture || prev.profilePicture
          }));
        }
        if (settingsRes.ok) {
          const settingsJson = await settingsRes.json();
          if (settingsJson.settings) {
            setSettings(prev => ({
              ...prev,
              notifications: settingsJson.settings.notifications_enabled ?? prev.notifications,
              autoExecute: (settingsJson.settings.auto_execute_threshold ?? 0) >= 80 ? true : prev.autoExecute,
              units: settingsJson.settings.preferred_units || prev.units
            }));
          }
        }
      } catch (e) {
        console.error('Failed to fetch profile/settings', e);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [isOpen, authenticatedFetch]);

  const getInitials = (name) => {
    return name ? name.charAt(0).toUpperCase() : 'U';
  };

  const handleProfilePictureUpload = (event) => {
    const file = event.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        setProfileData(prev => ({ ...prev, profilePicture: e.target.result }));
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSaveProfile = async () => {
    if (!authenticatedFetch) return handleSaveProfileLocal();
    setSaving(true);
    try {
      const res = await authenticatedFetch('http://localhost:5000/api/user/profile', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: profileData.username,
          email: profileData.email,
          profilePicture: profileData.profilePicture
        })
      });
      if (res.ok) {
        const json = await res.json();
        onProfileUpdate && onProfileUpdate(json.user || profileData);
        setIsEditingProfile(false);
      }
    } catch (e) {
      console.error('Failed to save profile', e);
    } finally {
      setSaving(false);
    }
  };

  const handleSaveProfileLocal = () => {
    if (onProfileUpdate) {
      onProfileUpdate(profileData);
    }
    setIsEditingProfile(false);
  };

  const ProfilePicture = ({ size = "w-8 h-8" }) => (
    <div className={`${size} rounded-full flex items-center justify-center overflow-hidden border-2 border-white/20 bg-gradient-to-br from-purple-600 to-blue-600`}>
      {profileData.profilePicture ? (
        <img 
          src={profileData.profilePicture} 
          alt="Profile" 
          className="w-full h-full object-cover"
        />
      ) : (
        <span className="text-white font-semibold text-sm">
          {getInitials(profileData.username)}
        </span>
      )}
    </div>
  );

  const SettingsPanel = () => (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Bell className="w-4 h-4 text-blue-400" />
          <span className="text-white text-sm">Notifications</span>
        </div>
        <button
          onClick={() => setSettings(prev => ({ ...prev, notifications: !prev.notifications }))}
          className={`w-10 h-6 rounded-full transition-colors ${
            settings.notifications ? 'bg-blue-600' : 'bg-gray-600'
          }`}
        >
          <div className={`w-4 h-4 bg-white rounded-full transition-transform ${
            settings.notifications ? 'translate-x-5' : 'translate-x-1'
          }`} />
        </button>
      </div>

      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Shield className="w-4 h-4 text-green-400" />
          <span className="text-white text-sm">Auto Execute Actions</span>
        </div>
        <button
          onClick={() => setSettings(prev => ({ ...prev, autoExecute: !prev.autoExecute }))}
          className={`w-10 h-6 rounded-full transition-colors ${
            settings.autoExecute ? 'bg-green-600' : 'bg-gray-600'
          }`}
        >
          <div className={`w-4 h-4 bg-white rounded-full transition-transform ${
            settings.autoExecute ? 'translate-x-5' : 'translate-x-1'
          }`} />
        </button>
      </div>

      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Globe className="w-4 h-4 text-purple-400" />
          <span className="text-white text-sm">Units</span>
        </div>
        <select
          value={settings.units}
          onChange={(e) => setSettings(prev => ({ ...prev, units: e.target.value }))}
          className="bg-white/10 border border-white/20 rounded-lg px-3 py-1 text-white text-sm focus:outline-none focus:border-blue-400"
        >
          <option value="metric" className="bg-gray-800">Metric</option>
          <option value="imperial" className="bg-gray-800">Imperial</option>
        </select>
      </div>

      <div className="flex justify-end pt-2">
        <button
          disabled={saving}
          onClick={async () => {
            if (!authenticatedFetch) return;
            setSaving(true);
            try {
              await authenticatedFetch('http://localhost:5000/api/farm/user/settings', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                  notifications_enabled: settings.notifications,
                  auto_execute_threshold: settings.autoExecute ? 80 : 0,
                  preferred_units: settings.units
                })
              });
              setIsSettingsOpen(false);
            } catch (e) {
              console.error('Failed to save settings', e);
            } finally {
              setSaving(false);
            }
          }}
          className="bg-green-600 hover:bg-green-700 text-white text-sm px-3 py-1.5 rounded-lg"
        >
          {saving ? 'Saving...' : 'Save Settings'}
        </button>
      </div>
    </div>
  );

  const EditProfilePanel = () => (
    <div className="space-y-4">
      {/* Profile Picture Upload */}
      <div className="flex flex-col items-center space-y-3">
        <div className="relative">
          <ProfilePicture size="w-16 h-16" />
          <button
            onClick={() => fileInputRef.current?.click()}
            className="absolute -bottom-1 -right-1 bg-blue-600 hover:bg-blue-700 rounded-full p-1.5 transition-colors"
          >
            <Camera className="w-3 h-3 text-white" />
          </button>
        </div>
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          onChange={handleProfilePictureUpload}
          className="hidden"
        />
        <span className="text-blue-300 text-xs">Click camera to upload</span>
      </div>

      {/* Name */}
      <div>
        <label className="block text-blue-200 text-sm font-medium mb-1">Name</label>
        <input
          type="text"
          value={profileData.username}
          onChange={(e) => setProfileData(prev => ({ ...prev, username: e.target.value }))}
          className="w-full bg-white/10 border border-white/20 rounded-lg px-3 py-2 text-white placeholder-blue-300 focus:outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-400/20"
        />
      </div>

      {/* Email */}
      <div>
        <label className="block text-blue-200 text-sm font-medium mb-1">Email</label>
        <input
          type="email"
          value={profileData.email}
          onChange={(e) => setProfileData(prev => ({ ...prev, email: e.target.value }))}
          className="w-full bg-white/10 border border-white/20 rounded-lg px-3 py-2 text-white placeholder-blue-300 focus:outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-400/20"
        />
      </div>

      {/* Save/Cancel Buttons */}
      <div className="flex space-x-2 pt-2">
        <button
          onClick={handleSaveProfile}
          className="flex-1 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white font-semibold py-2 px-4 rounded-lg transition-all duration-200"
        >
          Save Changes
        </button>
        <button
          onClick={() => setIsEditingProfile(false)}
          className="flex-1 bg-white/10 hover:bg-white/20 text-white font-semibold py-2 px-4 rounded-lg transition-all duration-200 border border-white/20"
        >
          Cancel
        </button>
      </div>
    </div>
  );

  return (
    <div className="relative" ref={dropdownRef}>
      {/* Profile Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center space-x-2 bg-white/10 hover:bg-white/20 rounded-lg px-3 py-2 transition-all duration-200 border border-white/20 focus:outline-none focus:ring-2 focus:ring-blue-400/30"
      >
        <ProfilePicture />
        <span className="text-blue-200 text-sm font-medium hidden sm:block">
          {profileData.username}
        </span>
        <div className={`transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`}>
          <svg className="w-4 h-4 text-blue-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </div>
      </button>

      {/* Dropdown Menu */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-80 bg-white/10 backdrop-blur-md rounded-2xl border border-white/20 shadow-2xl z-50 overflow-hidden">
          
          {/* Header */}
          <div className="p-4 border-b border-white/20">
            {!isEditingProfile && !isSettingsOpen ? (
              <div className="flex items-center space-x-3">
                <ProfilePicture size="w-12 h-12" />
                <div className="flex-1">
                  <h3 className="text-white font-semibold">{profileData.username}</h3>
                  <p className="text-blue-200 text-sm">{profileData.email}</p>
                </div>
                {loading && (
                  <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                )}
                <button
                  onClick={() => setIsEditingProfile(true)}
                  className="text-blue-400 hover:text-blue-300 transition-colors"
                >
                  <Edit3 className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <div className="flex items-center justify-between">
                <h3 className="text-white font-semibold">
                  {isEditingProfile ? 'Edit Profile' : 'Settings'}
                </h3>
                <button
                  onClick={() => {
                    setIsEditingProfile(false);
                    setIsSettingsOpen(false);
                  }}
                  className="text-blue-400 hover:text-blue-300 transition-colors"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            )}
          </div>

          {/* Content */}
          <div className="p-4">
            {isEditingProfile ? (
              <EditProfilePanel />
            ) : isSettingsOpen ? (
              <SettingsPanel />
            ) : (
              <div className="space-y-1">
                {/* Profile Section */}
                <div className="mb-3">
                  <div className="text-blue-200 text-xs uppercase tracking-wide font-medium mb-2 px-2">
                    Account
                  </div>
                  <button
                    onClick={() => setIsEditingProfile(true)}
                    className="w-full flex items-center space-x-3 px-3 py-2 text-white hover:bg-white/10 rounded-lg transition-colors"
                  >
                    <User className="w-4 h-4 text-blue-400" />
                    <span className="text-sm">Edit Profile</span>
                  </button>
                  <button
                    onClick={() => setIsSettingsOpen(true)}
                    className="w-full flex items-center space-x-3 px-3 py-2 text-white hover:bg-white/10 rounded-lg transition-colors"
                  >
                    <Settings className="w-4 h-4 text-purple-400" />
                    <span className="text-sm">Settings</span>
                  </button>
                </div>

                {/* System Info */}
                <div className="mb-3">
                  <div className="text-blue-200 text-xs uppercase tracking-wide font-medium mb-2 px-2">
                    System
                  </div>
                  <div className="px-3 py-2 text-xs text-blue-300 space-y-1">
                    <div className="flex justify-between">
                      <span>Digital Twin Status:</span>
                      <span className="text-green-400">Active</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Last Sync:</span>
                      <span>2 min ago</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Version:</span>
                      <span>v3.0</span>
                    </div>
                  </div>
                </div>

                {/* Logout */}
                <div className="pt-3 border-t border-white/20">
                  <button
                    onClick={() => {
                      setIsOpen(false);
                      logout();
                    }}
                    className="w-full flex items-center space-x-3 px-3 py-2 text-red-300 hover:bg-red-600/20 hover:text-red-200 rounded-lg transition-colors"
                  >
                    <LogOut className="w-4 h-4" />
                    <span className="text-sm">Sign Out</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ProfileDropdown;