/* ScummVM - Graphic Adventure Engine
 *
 * ScummVM is the legal property of its developers, whose names
 * are too numerous to list here. Please refer to the COPYRIGHT
 * file distributed with this source distribution.
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>.
 *
 */

#include "common/array.h"
#include "common/file.h"
#include "common/hashmap.h"
#include "common/hash-str.h"
#include "ultima/nuvie/misc/translation.h"

namespace Ultima {
namespace Nuvie {

typedef Common::HashMap<Common::String, Common::String> TranslationMap;

static const int kNumTables = 3;
static TranslationMap *tables[kNumTables] = { nullptr, nullptr, nullptr };
// keys usable as a prefix: at least 6 characters, ending with ' ' or '-'
// ("Thou dost see " followed by an object name built at runtime)
static Common::Array<Common::String> *prefixes[kNumTables] = { nullptr, nullptr, nullptr };
static Common::String prefix_result;
static int paused = 0; // TranslationPause
static const char *const table_files[kNumTables] = { "u6it_msg.tab", "u6it_cut.tab", "u6it_gui.tab" };

static Common::String unescape(const Common::String &s) {
	Common::String out;
	for (uint i = 0; i < s.size(); i++) {
		if (s[i] != '\\' || i + 1 == s.size()) {
			out += s[i];
			continue;
		}
		char c = s[++i];
		if (c == 'n')
			out += '\n';
		else if (c == 't')
			out += '\t';
		else if (c == 'x' && i + 2 < s.size()) {
			char hex[3] = { s[i + 1], s[i + 2], '\0' };
			out += (char)strtol(hex, nullptr, 16);
			i += 2;
		} else
			out += c;
	}
	return out;
}

static TranslationMap *load(TranslationTable t) {
	if (tables[t])
		return tables[t];
	tables[t] = new TranslationMap();
	prefixes[t] = new Common::Array<Common::String>();
	Common::File f;
	if (!f.open(Common::Path(table_files[t])))
		return tables[t];
	while (!f.eos()) {
		Common::String line = f.readLine();
		int tab = line.findFirstOf('\t');
		if (line.empty() || line[0] == '#' || tab < 0)
			continue;
		Common::String key = unescape(Common::String(line.c_str(), tab));
		(*tables[t])[key] = unescape(Common::String(line.c_str() + tab + 1));
		if (key.size() >= 6 && (key.lastChar() == ' ' || key.lastChar() == '-'))
			prefixes[t]->push_back(key);
	}
	return tables[t];
}

bool translation_active() {
	return !load(kTranslationScroll)->empty();
}

TranslationPause::TranslationPause() {
	paused++;
}

TranslationPause::~TranslationPause() {
	paused--;
}

const char *translate(const char *s, TranslationTable table) {
	TranslationMap *map = load(table);
	if (!s || map->empty() || paused)
		return s;
	TranslationMap::const_iterator it = map->find(s);
	if (it != map->end())
		return it->_value.c_str();
	// longest matching prefix
	const Common::String *best = nullptr;
	for (const Common::String &key : *prefixes[table])
		if (!strncmp(s, key.c_str(), key.size()) && (!best || key.size() > best->size()))
			best = &key;
	if (!best)
		return s;
	prefix_result = (*map)[*best] + (s + best->size());
	return prefix_result.c_str();
}

Common::String translate(const Common::String &s, TranslationTable table) {
	return Common::String(translate(s.c_str(), table));
}

const char *translate_ctxt(const char *context, const char *s, TranslationTable table) {
	TranslationMap *map = load(table);
	if (!s || map->empty() || paused)
		return s;
	Common::String key(context);
	key += '\x04';
	key += s;
	TranslationMap::const_iterator it = map->find(key);
	if (it != map->end())
		return it->_value.c_str();
	return translate(s, table);
}

char accented_vowel(char c) {
	switch (c) {
	case '[':
		return translation_active() ? 'a' : 0;
	case ']':
	case '|':
		return translation_active() ? 'e' : 0;
	case '{':
		return translation_active() ? 'i' : 0;
	case '_':
		return translation_active() ? 'o' : 0;
	case '=':
		return translation_active() ? 'u' : 0;
	default:
		return 0;
	}
}

} // End of namespace Nuvie
} // End of namespace Ultima
