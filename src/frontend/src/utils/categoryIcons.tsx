import type { IconType } from 'react-icons';
import { 
  MdWork, 
  MdPerson, 
  MdNewspaper, 
  MdLocalOffer, 
  MdWarning, 
  MdTrendingDown, 
  MdFolder 
} from 'react-icons/md';

/**
 * Maps email categories to their corresponding icons
 * Based on design document category icon specifications
 */
export const categoryIconMap: Record<string, IconType> = {
  'Work': MdWork,
  'Personal': MdPerson,
  'Newsletters': MdNewspaper,
  'Promotions': MdLocalOffer,
  'Urgent': MdWarning,
  'Low Priority': MdTrendingDown,
  'Uncategorized': MdFolder,
};

/**
 * Get the icon component for a given category
 * Falls back to folder icon if category is not recognized
 */
export function getCategoryIcon(category: string): IconType {
  return categoryIconMap[category] || MdFolder;
}

/**
 * Get the color class for a category icon
 */
export function getCategoryColor(category: string): string {
  const colorMap: Record<string, string> = {
    'Work': 'text-blue-600 dark:text-blue-400',
    'Personal': 'text-purple-600 dark:text-purple-400',
    'Newsletters': 'text-gray-600 dark:text-gray-400',
    'Promotions': 'text-green-600 dark:text-green-400',
    'Urgent': 'text-red-600 dark:text-red-400',
    'Low Priority': 'text-gray-500 dark:text-gray-500',
    'Uncategorized': 'text-gray-600 dark:text-gray-400',
  };
  
  return colorMap[category] || 'text-gray-600 dark:text-gray-400';
}
