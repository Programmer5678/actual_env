import React from 'react';
import { Link } from 'react-router-dom';
import { ZapIcon } from 'lucide-react';
const Header = () => {
  return <header className="bg-slate-800 text-white py-4 px-6 shadow-lg border-b border-slate-700">
      <div className="container mx-auto flex justify-center items-center">
        <Link to="/" className="flex items-center gap-3">
          <ZapIcon className="h-9 w-9 text-yellow-300 filter drop-shadow-[0_0_8px_rgba(253,224,71,0.8)] animate-pulse" />
          <h1 className="text-3xl font-bold tracking-wider text-white">
            YOSSI
          </h1>
          <ZapIcon className="h-9 w-9 text-yellow-300 filter drop-shadow-[0_0_8px_rgba(253,224,71,0.8)] animate-pulse" />
        </Link>
      </div>
    </header>;
};
export default Header;