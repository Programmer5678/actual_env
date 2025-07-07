import React, {useContext} from 'react';
import { Link } from 'react-router-dom';
import { FileSpreadsheetIcon, ListIcon } from 'lucide-react';
import {LanguageContext} from '../LanguageStuff'

const Home = () => {

  const lang  = useContext(LanguageContext)

  return <div className="max-w-3xl mx-auto">
      <section className="text-center mb-12">
        <h2 className="text-3xl font-bold text-white mb-4">
          {lang == 'en' ? "Welcome to YOSSI" : "ברוך הבא לYOSSI"}
        </h2>
        <p className="text-xl text-gray-300">
          {lang == 'en' ? "Excel Management Made Simple" : "ניהול מערכת הבנויה על אקסלים בקלי קלות"}
          </p>
      </section>
      <div className="grid md:grid-cols-2 gap-8">
        <Link to="/simple-request" className="bg-slate-800 p-8 rounded-lg shadow-md hover:shadow-lg transition-shadow flex flex-col items-center text-center border border-slate-700 hover:border-indigo-500">
          <FileSpreadsheetIcon className="h-16 w-16 text-indigo-400 mb-4" />
          <h3 className="text-xl font-semibold text-white mb-2">
            {lang == 'en' ? "Simple Excel Update" : "שינוי תוכן באקסל"}
          </h3>
          <p className="text-gray-300">
            {lang == 'en' ? "Send a request to update Excel with one click" : "שליחת בקשה לשינוי תוכן אקסל בקליק אחד"}
          </p>
        </Link>
        <Link to="/excel-updater" className="bg-slate-800 p-8 rounded-lg shadow-md hover:shadow-lg transition-shadow flex flex-col items-center text-center border border-slate-700 hover:border-indigo-500">
          <ListIcon className="h-16 w-16 text-indigo-400 mb-4" />
          <h3 className="text-xl font-semibold text-white mb-2">
            {lang == 'en' ? "Excel Row Manager" : "ניהול שורות אקסל"}
          </h3>
          <p className="text-gray-300">
            {lang == 'en' ? "Add, update, or remove multiple Excel rows" : "הוסף, שנה או מחק מספר שורות אקסל"}
          </p>
        </Link>
      </div>
    </div>;
};
export default Home;