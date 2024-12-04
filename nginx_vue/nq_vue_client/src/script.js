import moment from 'moment';

export function removeTime(date) {

  if (date instanceof Date) return `${date.getFullYear()}-${date.getMonth() + 1}-${date.getDate()}`;
  return date;

}

export function formate_datetime(date) {
  const a = moment(date);
  const check = a.isValid();
  if (check) return moment(date).format('YYYY-MM-DDTHH:mm:ss');
  return date;


}

export function isTauri() {
  return typeof window !== 'undefined' && window.__TAURI__ !== undefined;
}

export function get_date(date) {
  const formattedDate = new Intl.DateTimeFormat('en-CA').format(new Date(date));
  return formattedDate
}


export function get_issue_uid(val) {
  // Check if val is a string and matches the regex
  const matches = typeof val === 'string' ? val.match(/.{1,3}/g) : null;
  // Return the joined string if matches is not null, otherwise return an empty string or fallback value
  return matches ? matches.join('-') : '';
}