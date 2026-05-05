import { useNavigate } from "react-router-dom";
import { FiArrowRight, FiShield, FiTrendingUp, FiLock, FiGlobe } from "react-icons/fi";
import { FaDiscord } from "react-icons/fa6";

const HomePage = () => {
  const navigate = useNavigate();

  return (
    <div className="max-w-5xl mx-auto px-6 py-16 flex flex-col items-center">
      {/* Header / Logo */}
      <div className="w-full flex justify-between items-center mb-24 sticky top-0 z-50 bg-black/80 backdrop-blur-md py-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg border border-accent-yellow flex items-center justify-center bg-black">
            <div className="w-4 h-4 rounded-sm bg-accent-maroon rotate-45"></div>
          </div>
          <div className="text-xl font-bold tracking-tighter italic text-white">
            EatIA
          </div>
        </div>
        <div className="hidden md:flex gap-8 text-sm text-secondary uppercase tracking-widest">
          <div className="hover:text-white transition-colors cursor-pointer" onClick={() => navigate("/card")}>
            Carte de la demo
          </div>
          <a href="#usage" className="hover:text-white transition-colors">Cas d'Usage</a>
          <a href="#roi" className="hover:text-white transition-colors">Performance</a>
          <a href="#ethique" className="hover:text-white transition-colors">Éthique</a>
        </div>
      </div>

      {/* Hero Section */}
      <div className="text-center mb-32">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full border border-accent-maroon/30 bg-accent-maroon/5 text-accent-yellow text-xs mb-8 uppercase tracking-widest">
          Souveraineté Totale — LLM Local (Qwen 2.5)
        </div>
        <h1 className="text-6xl md:text-7xl font-light mb-8 tracking-tighter leading-none">
          L'IA qui respecte votre <br />
          <span className="text-accent-yellow">Savoir-faire.</span>
        </h1>
        <p className="text-xl text-secondary max-w-2xl mx-auto mb-12 font-light leading-relaxed">
          Ne laissez plus jamais un client sans réponse. EatIA gère vos commandes et réservations en toute autonomie.
        </p>

        <div className="flex flex-col md:flex-row gap-4 justify-center">
          <button
            onClick={() => navigate("/chat")}
            className="flex items-center justify-center gap-2 bg-white text-black px-10 py-5 rounded-full font-bold hover:bg-accent-yellow transition-all transform hover:scale-105"
          >
            Lancer la démo locale <FiArrowRight />
          </button>
          <button 
            onClick={() => window.open("https://discord.com/oauth2/authorize?client_id=1488868975445282846&permissions=8&integration_type=0&scope=bot", "_blank")} 
            className="flex items-center justify-center gap-2 border border-white/10 px-10 py-5 rounded-full font-bold hover:bg-white/5 transition-all"
          >
            <FaDiscord className="text-[#5865F2]" /> Ajouter sur Discord
          </button>
        </div>
      </div>

      {/* Cas d'Usage */}
      <div id="usage" className="w-full mb-32">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-light tracking-tighter mb-4">
            Une intelligence <span className="text-accent-yellow">polyvalente</span>.
          </h2>
          <p className="text-secondary font-light">
            EatIA exécute des tâches concrètes pour capturer chaque opportunité de vente.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Case 1: Réservations */}
          <div className="group p-6 border border-white/5 rounded-2xl hover:border-accent-yellow/30 transition-all bg-black">
            <div className="w-10 h-10 rounded-full bg-accent-yellow/10 flex items-center justify-center text-accent-yellow mb-6">
              <FiArrowRight className="-rotate-45" />
            </div>
            <h3 className="text-lg font-medium mb-2">Réservations</h3>
            <p className="text-sm text-secondary font-light leading-relaxed">
              Vérification des disponibilités en temps réel et confirmation automatique des tables.
            </p>
          </div>

          {/* Case 2: Click & Collect */}
          <div className="group p-6 border border-white/5 rounded-2xl hover:border-accent-yellow/30 transition-all bg-black">
            <div className="w-10 h-10 rounded-full bg-accent-maroon/10 flex items-center justify-center text-accent-maroon mb-6">
              <FiArrowRight className="-rotate-45" />
            </div>
            <h3 className="text-lg font-medium mb-2">Click & Collect</h3>
            <p className="text-sm text-secondary font-light leading-relaxed">
              Composition du panier et validation de commande sans attente pour le client.
            </p>
          </div>

          {/* Case 3: Allergènes */}
          <div className="group p-6 border border-white/5 rounded-2xl hover:border-accent-yellow/30 transition-all bg-black">
            <div className="w-10 h-10 rounded-full bg-accent-yellow/10 flex items-center justify-center text-accent-yellow mb-6">
              <FiShield />
            </div>
            <h3 className="text-lg font-medium mb-2">Menu & Sécurité</h3>
            <p className="text-sm text-secondary font-light leading-relaxed">
              Réponses précises sur les allergènes déclarés et recommandations intelligentes.
            </p>
          </div>

          {/* Case 4: Disponibilité 24/7 */}
          <div className="group p-6 border border-white/5 rounded-2xl hover:border-accent-yellow/30 transition-all bg-black">
            <div className="w-10 h-10 rounded-full bg-accent-maroon/10 flex items-center justify-center text-accent-maroon mb-6">
              <FiGlobe />
            </div>
            <h3 className="text-lg font-medium mb-2">Toujours en ligne</h3>
            <p className="text-sm text-secondary font-light leading-relaxed">
              Support multilingue disponible jour et nuit pour ne plus rater d'appels.
            </p>
          </div>
        </div>
      </div>

      {/* KPIs & ROI Section */}
      <div id="roi" className="w-full mb-32">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-light tracking-tighter mb-4">
            Performance & <span className="text-accent-yellow">Impact Business</span>.
          </h2>
          <p className="text-secondary font-light max-w-2xl mx-auto">
            L'automatisation au service de votre rentabilité, avec des résultats mesurables en continu.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="p-8 border border-white/5 rounded-3xl bg-white/2">
            <FiTrendingUp className="text-accent-yellow text-3xl mb-6" />
            <div className="text-4xl font-bold mb-2">+24%</div>
            <div className="text-sm text-secondary uppercase tracking-widest mb-4">Panier Moyen</div>
            <div className="h-1 w-full bg-white/5 rounded-full overflow-hidden">
              <div className="h-full bg-accent-yellow w-[74%]"></div>
            </div>
            <p className="text-xs text-secondary mt-4 italic">Grâce à l'upselling automatique et suggéré.</p>
          </div>

          <div className="p-8 border border-white/5 rounded-3xl bg-white/2">
            <FiLock className="text-accent-maroon text-3xl mb-6" />
            <div className="text-4xl font-bold mb-2">0€</div>
            <div className="text-sm text-secondary uppercase tracking-widest mb-4">Coûts API</div>
            <div className="h-1 w-full bg-white/5 rounded-full overflow-hidden">
              <div className="h-full bg-accent-maroon w-full"></div>
            </div>
            <p className="text-xs text-secondary mt-4 italic">Modèle local via Ollama — aucune dépendance externe.</p>
          </div>

          <div className="p-8 border border-white/5 rounded-3xl bg-white/2">
            <FiShield className="text-accent-yellow text-3xl mb-6" />
            <div className="text-4xl font-bold mb-2">-50%</div>
            <div className="text-sm text-secondary uppercase tracking-widest mb-4">Appels Entrants</div>
            <div className="h-1 w-full bg-white/5 rounded-full overflow-hidden">
              <div className="h-full bg-accent-yellow w-[50%]"></div>
            </div>
            <p className="text-xs text-secondary mt-4 italic">Réduction du volume d'appels grâce à la disponibilité 24/7.</p>
          </div>
        </div>
      </div>

      {/* Éthique & Responsabilité */}
      <div
        id="ethique"
        className="w-full p-12 rounded-[40px] bg-linear-to-b from-white/3 to-transparent border border-white/5 text-center"
      >
        <h2 className="text-3xl font-light mb-6 tracking-tight">
          Engagement Éthique & Transparence
        </h2>
        <p className="text-secondary max-w-3xl mx-auto mb-10 leading-relaxed">
          EatIA est un assistant transparent : il ne simule aucune empathie artificielle et 
          ne cherche pas à se faire passer pour un humain.
        </p>
        <div className="flex flex-wrap justify-center gap-10 opacity-50 grayscale hover:grayscale-0 transition-all text-xs font-bold uppercase tracking-[0.2em]">
          <div className="flex flex-col gap-1">
            <span className="text-accent-yellow">Souveraineté</span>
            <span>100% LOCAL FIRST</span>
          </div>
          <div className="flex flex-col gap-1">
            <span className="text-accent-yellow">Confidentialité</span>
            <span>RGPD : ZÉRO STOCKAGE</span>
          </div>
          <div className="flex flex-col gap-1">
            <span className="text-accent-yellow">Sécurité</span>
            <span>CONTRÔLE ALLERGÈNES</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default HomePage;