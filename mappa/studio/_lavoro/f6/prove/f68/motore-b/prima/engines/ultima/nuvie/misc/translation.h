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

#ifndef NUVIE_MISC_TRANSLATION_H
#define NUVIE_MISC_TRANSLATION_H

#include "common/str.h"

namespace Ultima {
namespace Nuvie {

/*
 * Fan translations of the engine's own strings.
 *
 * The game directory may contain three tables, each line "english<TAB>translation"
 * with \n \t \\ and \xNN escapes; the translation is already encoded for the
 * font that will draw it:
 *   u6it_msg.tab  strings shown in the message scroll and in the views (U6.CH)
 *   u6it_cut.tab  strings drawn by cutscenes, i.e. intro and ending (U6.SET)
 *   u6it_gui.tab  menus and dialogs drawn with GUI_DefaultFont (ISO-8859-1)
 * A string is replaced only on an exact match; without the tables nothing changes.
 * A key may start with a context and \x04, as gettext does, for a string that
 * needs a different translation in one place (see translate_ctxt()).
 */
enum TranslationTable {
	kTranslationScroll = 0,
	kTranslationCutscene = 1,
	kTranslationGui = 2
};

bool translation_active();
const char *translate(const char *s, TranslationTable table = kTranslationScroll);
Common::String translate(const Common::String &s, TranslationTable table = kTranslationScroll);
// Looks up "context\x04s" first, then s
const char *translate_ctxt(const char *context, const char *s, TranslationTable table = kTranslationScroll);

// While one lives, translate() and translate_ctxt() give every string back as it is: for a text
// that is already in the language of the game (the in-game journal, misc/journal.cpp)
class TranslationPause {
public:
	TranslationPause();
	~TranslationPause();
};

/*
 * The Italian build draws the accented letters of the conversations with the glyphs of
 * six ASCII bytes: [ a grave, ] e grave, | e acute, { i grave, _ o grave, = u grave
 * (tools/README.md, "Glifi delle lettere accentate"). For such a byte this gives the plain
 * vowel ('a', 'e', 'i', 'o', 'u'), for any other byte 0; always 0 without a translation.
 */
char accented_vowel(char c);

} // End of namespace Nuvie
} // End of namespace Ultima

#endif
