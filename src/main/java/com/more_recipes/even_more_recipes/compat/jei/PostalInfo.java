package com.more_recipes.even_more_recipes.compat.jei;

import com.more_recipes.even_more_recipes.postal.Postal;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;

/**
 * JEI info pages of Vanilla+ Logistics ({@code createevenmorerecipes.info.postal.*}). The numbers in that text (bag sizes 8 / 16 /
 * 27 / 36, stamp uses 16, book addresses 16, bell pulse 8 ticks, crate 27 slots) are copied by hand from {@code Postal},
 * {@code AddressStampItem}, {@code AddressBookData}, {@code DeliveryBellBlock} and {@code PackageCrateBlockEntity}: change them together.
 */
final class PostalInfo {

    private static final String KEY = "createevenmorerecipes.info.postal.";

    static void register(IRecipeRegistration registration) {
        registration.addItemStackInfo(Postal.PACKAGE_BAG.toStack(), Component.translatable(KEY + "bag1"), Component.translatable(KEY + "bag2"));
        Component courier = Component.translatable(KEY + "courier");
        registration.addItemStackInfo(Postal.BRONZE_COURIER_BAG.toStack(), courier);
        registration.addItemStackInfo(Postal.STEEL_COURIER_BAG.toStack(), courier);
        registration.addItemStackInfo(Postal.TITANIUM_COURIER_BAG.toStack(), courier);
        registration.addItemStackInfo(Postal.PACKAGE_CRATE_ITEM.toStack(), Component.translatable(KEY + "crate1"), Component.translatable(KEY + "crate2"));
        registration.addItemStackInfo(Postal.ADDRESS_STAMP.toStack(), Component.translatable(KEY + "stamp1"), Component.translatable(KEY + "stamp2"));
        registration.addItemStackInfo(Postal.ADDRESS_BOOK.toStack(), Component.translatable(KEY + "book1"), Component.translatable(KEY + "book2"));
        registration.addItemStackInfo(Postal.DELIVERY_BELL_ITEM.toStack(), Component.translatable(KEY + "bell"));
    }

    private PostalInfo() {}
}
