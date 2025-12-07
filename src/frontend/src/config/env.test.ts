/**
 * Environment Configuration Tests
 * 
 * Tests for environment variable access and validation.
 */

import { describe, it, expect } from 'vitest';
import { env, validateEnv, getEnvInfo } from './env';

describe('Environment Configuration', () => {
  describe('env object', () => {
    it('should have all required properties', () => {
      expect(env).toHaveProperty('backendScriptPath');
      expect(env).toHaveProperty('pythonExecutable');
      expect(env).toHaveProperty('configPath');
      expect(env).toHaveProperty('apiEndpoint');
      expect(env).toHaveProperty('digestDir');
      expect(env).toHaveProperty('mode');
      expect(env).toHaveProperty('isProduction');
      expect(env).toHaveProperty('isDevelopment');
    });

    it('should have default values for required properties', () => {
      expect(env.backendScriptPath).toBeTruthy();
      expect(env.pythonExecutable).toBeTruthy();
      expect(env.configPath).toBeTruthy();
      expect(env.apiEndpoint).toBeTruthy();
      expect(env.digestDir).toBeTruthy();
    });

    it('should have correct default values', () => {
      expect(env.pythonExecutable).toBe('python');
      expect(env.apiEndpoint).toBe('/api/generate-digest');
    });

    it('should have boolean flags for mode', () => {
      expect(typeof env.isProduction).toBe('boolean');
      expect(typeof env.isDevelopment).toBe('boolean');
    });
  });

  describe('validateEnv', () => {
    it('should not throw when all required variables are set', () => {
      expect(() => validateEnv()).not.toThrow();
    });
  });

  describe('getEnvInfo', () => {
    it('should return environment information', () => {
      const info = getEnvInfo();
      
      expect(info).toHaveProperty('mode');
      expect(info).toHaveProperty('isProduction');
      expect(info).toHaveProperty('isDevelopment');
      expect(info).toHaveProperty('backendScriptPath');
      expect(info).toHaveProperty('digestDir');
      expect(info).toHaveProperty('apiEndpoint');
    });

    it('should return correct types', () => {
      const info = getEnvInfo();
      
      expect(typeof info.mode).toBe('string');
      expect(typeof info.isProduction).toBe('boolean');
      expect(typeof info.isDevelopment).toBe('boolean');
      expect(typeof info.backendScriptPath).toBe('string');
      expect(typeof info.digestDir).toBe('string');
      expect(typeof info.apiEndpoint).toBe('string');
    });
  });
});
