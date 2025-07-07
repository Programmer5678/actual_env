import { Link } from 'react-router-dom';
import { ArrowLeftIcon } from 'lucide-react';
import { useContext } from 'react';
import { LanguageContext } from '../LanguageStuff';

const LinkToHomePage = () => {
  const lang = useContext(LanguageContext);

  return (
    <Link
      to="/"
      className="inline-flex items-center text-indigo-400 hover:text-indigo-300 mb-6"
    >
      <ArrowLeftIcon
        className={`h-4 w-4 mr-1 ${lang === 'en' ? '' : 'rotate-container-180'}`}
      />
      {lang === 'en' ? 'Back to Home' : 'חזור'}
    </Link>
  );
};

export default LinkToHomePage;
