import { useNavigate } from 'react-router-dom';
import { FiArrowLeft } from 'react-icons/fi';
import menu from '../../../backend/data/restaurant_config.json';

export const CardPage = () => {
  const navigate = useNavigate();
  const menuData = menu.restaurant.menu;
  const categories = [...new Set(menuData.map(item => item.category))];


  return (
    <div className="min-h-screen bg-neutral-900 py-12 px-4 flex flex-col items-center">

      <div className="max-w-4xl w-full mb-6">
        <button 
          onClick={() => navigate(-1)}
          className="flex items-center gap-2 text-neutral-400 hover:text-white transition-colors"
        >
          <FiArrowLeft /> Retour
        </button>
      </div>

      <div className="max-w-4xl w-full bg-[#fdfaf1] text-neutral-900 p-12 shadow-2xl border-8 border-[#f5f1e3] font-serif">
        
        <header className="text-center mb-16 border-b-2 border-neutral-900 pb-8">
          <h1 className="text-6xl font-bold uppercase tracking-tighter mb-2">La Pizzeria</h1>
          <p className="text-sm italic tracking-[0.3em] uppercase">Cucina Tradizionale • Dal 2024</p>
        </header>

        <div className="grid md:grid-cols-2 gap-16">
          {categories.map(cat => (
            <section key={cat} className="mb-8">
              <h2 className="text-2xl font-bold uppercase border-b border-neutral-300 mb-6 pb-1">
                {cat === "drink" ? "Boisson" : cat}
              </h2>
              
              <div className="space-y-6">
                {menuData.filter(item => item.category === cat).map(item => (
                  <div key={`${item.name}-${cat}`} className={item.available ? '' : 'opacity-40'}>
                    <div className="flex justify-between items-baseline gap-2">
                      <h3 className="text-lg font-bold uppercase">{item.name}</h3>
                      <div className="grow border-b border-dotted border-neutral-400 mb-1"></div>
                      <span className="font-bold">
                        {typeof item.prices === "object"
                          ? item.prices.medium.toFixed(2)
                          : Number(item.prices).toFixed(2)
                        }€
                      </span>
                    </div>
                    <p className="text-sm italic text-neutral-600 leading-tight mt-1">
                      {item.ingredients.join(', ')}
                    </p>
                    {!item.available && <span className="text-[10px] uppercase font-bold text-red-700">Momentanément épuisé</span>}
                  </div>
                ))}
              </div>
            </section>
          ))}
        </div>
      </div>
    </div>
  );
};
