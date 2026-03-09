/**
 * List of platform names to remove from filenames
 */
const PLATFORM_NAMES = [
  'naukri',
  'hirist',
  'linkedin',
  'linked',
  'indeed',
  'monster',
  'shine',
  'timesjobs',
  'glassdoor',
  'ziprecruiter',
  'dice',
  'careerbuilder',
  'jobstreet',
  'seek',
  'reed',
  'totaljobs',
  'cv-library',
  'jobsdb',
  'foundit',
  'jobsite',
]

/**
 * Cleans a filename by removing platform names and keeping only the candidate name
 * @param filename - The original filename
 * @returns The cleaned filename with only the candidate name
 */
export function cleanFilename(filename: string): string {
  // Get the file extension
  const lastDotIndex = filename.lastIndexOf('.')
  const extension = lastDotIndex !== -1 ? filename.substring(lastDotIndex) : ''
  const nameWithoutExtension = lastDotIndex !== -1 
    ? filename.substring(0, lastDotIndex) 
    : filename

  // Remove platform names (case-insensitive)
  let cleanedName = nameWithoutExtension
  for (const platform of PLATFORM_NAMES) {
    // Remove platform name with various separators
    const patterns = [
      new RegExp(`\\b${platform}\\b`, 'gi'),
      new RegExp(`${platform}[_-]`, 'gi'),
      new RegExp(`[_-]${platform}\\b`, 'gi'),
      new RegExp(`${platform}`, 'gi'),
    ]
    
    patterns.forEach(pattern => {
      cleanedName = cleanedName.replace(pattern, '')
    })
  }

  // Clean up multiple separators and trim
  cleanedName = cleanedName
    .replace(/[_-]+/g, '_') // Replace multiple underscores/hyphens with single underscore
    .replace(/^[_-]+|[_-]+$/g, '') // Remove leading/trailing separators
    .trim()

  // If cleaned name is empty, use original name without extension
  if (!cleanedName) {
    cleanedName = nameWithoutExtension
  }

  return cleanedName + extension
}

