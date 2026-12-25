import { motion, useReducedMotion } from "framer-motion";

export function Splash() {
  const reduce = useReducedMotion();
  return (
    <motion.div className="splash" initial={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.28 }}>
      <motion.div
        initial={reduce ? false : { opacity: 0, scale: 0.92 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.4, ease: "easeOut" }}
        style={{ textAlign: "center" }}
      >
        <div className="splash-mark">ID</div>
        <h1 style={{ margin: "18px 0 6px" }}>IDP</h1>
        <p>Traitement intelligent des documents</p>
      </motion.div>
    </motion.div>
  );
}
