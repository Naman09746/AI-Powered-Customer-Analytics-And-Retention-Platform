import React from "react";
import { motion } from "framer-motion";

const Home = () => {
  return (
    <motion.div
      initial={{ opacity: 0, y: -50 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      style={{
        textAlign: "center",
        padding: "50px",
      }}
    >
      <h1>🚀 Welcome to CARP!</h1>
      <p>Your AI-Powered Customer Analytics & Retention Platform.</p>
    </motion.div>
  );
};

export default Home;
